from transformers import BertTokenizer, BertForSequenceClassification
from transformers import TextClassificationPipeline
from captum.attr import GradientShap
from captum.attr import configure_interpretable_embedding_layer, remove_interpretable_embedding_layer
import torch
from logger import setup_logger
from task_progression import update_status
from file_status import FileProcessStatus

LOGGER = setup_logger(name=__name__)

MODEL_PATH = 'model'
TOKENIZER_PATH = 'tokenizer'
ATTRIBUTION_ALGO = 'shap'

class InferenceHandler:
    """
    Handles the inference process for text classification.

    Attributes:
        tokenizer_kwargs (dict): Keyword arguments for the tokenizer.
        tokenizer (BertTokenizer): The tokenizer used for tokenization.
        model (BertForSequenceClassification): The pre-trained model for sequence classification.
        pipe (TextClassificationPipeline): The pipeline for text classification.
        gs (GradientShap): The GradientShap object for computing attributions.

    Methods:
        process: Processes a batch of text and returns the predictions and attributions.
        predict: Predicts the labels for a batch of text.
        get_attributions: Computes the attributions for a batch of text.
    """

    
    def __init__(self):

        self.model = BertForSequenceClassification.from_pretrained(MODEL_PATH)
        self.model.eval()
        self.model.zero_grad()

        self.max_token_length = self.model.config.max_position_embeddings
        self.tokenizer_kwargs = { 'padding': True, 'truncation': True, 'max_length': self.max_token_length }
        self.tokenizer = BertTokenizer.from_pretrained(TOKENIZER_PATH, use_fast=True)

        self.pipe = TextClassificationPipeline(
            model=self.model,
            tokenizer=self.tokenizer,
            top_k=None,
        )

        def foward_func(
            inputs_embeds,
            token_type_ids=None, 
            attention_mask=None,
        ):
            return self.model(
                inputs_embeds=inputs_embeds,
                token_type_ids=token_type_ids, 
                attention_mask=attention_mask,
            ).logits

        self.gs = GradientShap(foward_func)

    def process(self, batch: list[str], file_id: str) -> dict:
        """
        Processes a batch of text and returns the predictions and attributions.

        Args:
            batch (list[str]): The batch of text to process.
            ids (list[str]): list of ids forming the batch.

        Returns:
            dict: A dictionary containing the predictions, attributions, errors, and attribution algorithm.
        """        
        predictions = self.predict(batch)
        update_status(file_id, FileProcessStatus.ATRIBUTIONS)
        attributions, errors = self.get_attributions(batch, file_id)
        return [
            {
                'prediction': prediction,
                'attributions': attribution,
                'attributionsError': error,
                'attributionsAlgo': ATTRIBUTION_ALGO,
                'chunk': chunk,
            } for chunk, prediction, attribution, error in zip(batch, predictions, attributions, errors)
        ]

    def predict(self, batch: list[str]):
        """
        Predicts the labels for a batch of text.

        Args:
            batch (list[str]): The batch of text to predict.

        Returns:
            The predicted labels for the input text.
        """
        LOGGER.debug('Computing batch predictions')
        return self.pipe(batch, **self.tokenizer_kwargs)
    
    def get_attributions(self, batch, file_id: str):
        """
        Computes the attributions for a batch of text.

        Args:
            batch (list[str]): The batch of text to compute attributions for.

        Returns:
            tuple: A tuple containing the attributions and errors.
        """

        interpretable_embedding = configure_interpretable_embedding_layer(
            self.model,
            'bert.embeddings.word_embeddings'
        )

        def construct_embedded(input_ids, ref_ids):
            emb_input_ids = interpretable_embedding.indices_to_embeddings(input_ids)
            emb_ref_ids = interpretable_embedding.indices_to_embeddings(ref_ids)
            return emb_input_ids, emb_ref_ids

        def construct_ref_seq(input_ids):
            ref_token_id = self.tokenizer.pad_token_id
            def construct_ref_seq_inplace(sequence, seq_refs):
                for j, item in enumerate(sequence):
                    if item in self.tokenizer.all_special_ids:
                        seq_refs[j] = item.item()

            refs = torch.ones_like(input_ids) * ref_token_id
            if input_ids.dim() == 1:
                return construct_ref_seq_inplace(input_ids, refs)

            for i, seq in enumerate(input_ids):
                update_status(file_id, FileProcessStatus.REFERENCE_SEQUENCE, (i/ len(input_ids)) * 100)
                construct_ref_seq_inplace(seq, refs[i])
        
            return refs
        
        def package_attribution(input_ids, attributions):
            packaged = []
            i = 0
            for seq, seq_attr in zip(input_ids, attributions):
                update_status(file_id, FileProcessStatus.PACKAGING_ATTRIBUTIONS,(i /len(zip(input_ids, attributions)) )* 100)
                i += 1
                current = []
                tokens = self.tokenizer.convert_ids_to_tokens(seq)
                for token, attribution in zip(tokens, seq_attr):
                    if token not in self.tokenizer.all_special_tokens:
                        current.append({ 'token': token, 'attribution': attribution })
                packaged.append(current)
            return packaged
        
        LOGGER.debug('Computing batch token attributions')
    
        tokenized = self.tokenizer(
            batch,
            **self.tokenizer_kwargs,
            return_tensors='pt',
        )

        ref_ids = construct_ref_seq(tokenized['input_ids'])
        emb_input_ids, emb_ref_ids = construct_embedded(tokenized['input_ids'], ref_ids)
        update_status(file_id, FileProcessStatus.CONSTRUCTING_ATTRIBUTES)
        attributions, errors = self.gs.attribute(
            inputs=emb_input_ids,
            baselines=emb_ref_ids,
            additional_forward_args=(tokenized['token_type_ids'], tokenized['attention_mask']),
            target=self.model.config.label2id['LUNG_CANCER'],
            return_convergence_delta=True
        )
        token_attributions = attributions.sum(dim=-1)
        update_status(file_id, FileProcessStatus.ATTRIBUTES_NORM)
        token_attributions_norm = torch.norm(token_attributions, dim=-1)
        update_status(file_id, FileProcessStatus.NORMALISING_TOKENS)
        token_attributions = torch.div(token_attributions, token_attributions_norm.reshape(-1, 1))

        remove_interpretable_embedding_layer(self.model, interpretable_embedding)
        return package_attribution(
            input_ids=tokenized['input_ids'],
            attributions=token_attributions.tolist()
        ), errors.tolist()

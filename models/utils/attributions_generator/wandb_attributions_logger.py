from transformers.integrations import WandbCallback
import wandb
import torch
from datasets import ClassLabel
from captum.attr import GradientShap
from captum.attr import configure_interpretable_embedding_layer, remove_interpretable_embedding_layer
from captum.attr import visualization as viz
import math
from .html_attributions_generator import AttributionsDataRecord, visualize_text

DEFAULT_SAMPLE_SIZE = 10

# https://docs.wandb.ai/guides/integrations/huggingface
# https://docs.wandb.ai/guides/integrations/huggingface#custom-logging-log-and-view-evaluation-samples-during-training
# https://captum.ai/tutorials/Bert_SQUAD_Interpret
# https://docs.wandb.ai/guides/track/log/media

class WandbAttributionsLoggerCallback(WandbCallback):
    """
    Callback class for logging attributions using Wandb.

    Args:
        model (torch.nn.Module): The model to compute attributions for.
        tokenizer (transformers.PreTrainedTokenizer): The tokenizer used for tokenizing the input text.
        validation (datasets.Dataset): The validation dataset.
        device (torch.device): The device to run the model on.
        sample_size (int, optional): The number of samples to compute attributions for. Defaults to DEFAULT_SAMPLE_SIZE.
        batch_size (int, optional): The batch size for computing attributions. Defaults to DEFAULT_SAMPLE_SIZE.
        freq (int, optional): The frequency of logging attributions. Defaults to DEFAULT_LOGGING_FREQ.
    """

    def __init__(self,
                 model,
                 tokenizer,
                 validation,
                 device,
                 sample_size=DEFAULT_SAMPLE_SIZE,
                 batch_size=DEFAULT_SAMPLE_SIZE):
        super().__init__()
        self.model = model
        self.tokenizer = tokenizer
        self.sample = validation.select(range(sample_size))
        self.class_label: ClassLabel = validation.features['label']
        self.batch_size = batch_size
        self.device = device
        viz.VisualizationDataRecord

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

    def get_attributions(self, batch_inputs):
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
                construct_ref_seq_inplace(seq, refs[i])

            return refs

        ref_ids = construct_ref_seq(batch_inputs['input_ids'])
        emb_input_ids, emb_ref_ids = construct_embedded(batch_inputs['input_ids'], ref_ids)

        attributions, errors = self.gs.attribute(
            inputs=emb_input_ids,
            baselines=emb_ref_ids,
            additional_forward_args=(batch_inputs['token_type_ids'], batch_inputs['attention_mask']),
            target=self.class_label.str2int('Lung_Cancer'),
            return_convergence_delta=True,
        )

        token_attributions = attributions.sum(dim=-1)
        token_attributions_norm = torch.norm(token_attributions, dim=-1)
        token_attributions = torch.div(token_attributions, token_attributions_norm.reshape(-1, 1))

        remove_interpretable_embedding_layer(self.model, interpretable_embedding)

        return token_attributions, errors

    def on_evaluate(self, args, state, control, **kwargs):
        """
        Callback function called during evaluation.

        Args:
            args: The arguments passed to the evaluation function.
            state: The state of the evaluation.
            control: The control object for the evaluation.
            **kwargs: Additional keyword arguments.

        Returns:
            None
        """

        print('COMPUTING ATTRIBUTIONS')
        super().on_evaluate(args, state, control, **kwargs)

        model_device = self.model.device

        self.model.to(self.device)

        self.model.eval()

        representations = []
        for i_batch in range(math.ceil(len(self.sample)/self.batch_size)):
            batch = self.sample[i_batch*self.batch_size:self.batch_size*(i_batch + 1)]
            labels = batch['label']
            inputs = {k: v.to(self.device) for k, v in batch.items() if k != 'label'}
            predictions = self.model(**inputs).logits

            batch_attrs, errors = self.get_attributions(inputs)

            batch_reps = [
                AttributionsDataRecord(
                    word_attributions=attrs,
                    pred_prob=torch.max(torch.softmax(prediction, dim=-1)),
                    pred_class=self.class_label.int2str(torch.argmax(prediction).item()),
                    true_class=self.class_label.int2str(label.item()),
                    attr_class=self.class_label.int2str(torch.argmax(prediction).item()),
                    attr_score=attrs.sum(),
                    raw_input_ids=self.tokenizer.convert_ids_to_tokens(input_ids),
                    convergence_score=error,
                ) for
                prediction,
                attrs,
                error,
                input_ids,
                label in zip(predictions,
                             batch_attrs,
                             errors,
                             batch['input_ids'],
                             labels)
            ]
            representations.extend(batch_reps)

            for v in inputs.values():
                v.to('cpu')

        htmls = [visualize_text([rep]) for rep in representations]
        print('ADDING HTMTL attributions')

        self._wandb.log({'attributions': [wandb.Html(html) for html in htmls]})

        self.model.to(model_device)
        self.model.train()

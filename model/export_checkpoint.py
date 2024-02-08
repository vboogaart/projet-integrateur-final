from transformers import BertTokenizer, BertForSequenceClassification
import os

CHECKPOINT_PATH = 'model/bert/checkpoint-2500'
WEIGHTS_DIR = 'app/services/inference/model'
MODEL_PATH = os.path.join(WEIGHTS_DIR, 'bert_v1_2500')
TOKENIZER_PATH = os.path.join(WEIGHTS_DIR, 'bert_v1_tokenizer')

os.makedirs(WEIGHTS_DIR, exist_ok=True)

label2id = {
    'Colon_Cancer': 0,
    'Lung_Cancer': 1,
    'Thyroid_Cancer': 2,
}

id2label = {
    0: 'Colon_Cancer',
    1: 'Lung_Cancer',
    2: 'Thyroid_Cancer',
}

model = BertForSequenceClassification.from_pretrained(CHECKPOINT_PATH, label2id=label2id, id2label=id2label)
tokenizer = BertTokenizer.from_pretrained('bert-base-uncased', use_fast=True)
model.save_pretrained(MODEL_PATH)
tokenizer.save_pretrained(TOKENIZER_PATH)

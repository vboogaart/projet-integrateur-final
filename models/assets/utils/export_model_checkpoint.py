from transformers import BertTokenizer, BertForSequenceClassification
import os

CHECKPOINT_PATH = 'app/services/inference/model/biobert-pub-v2-syn-chunk-2024-03-17-17_12_29'
WEIGHTS_DIR = 'app/services/inference/model'
MODEL_PATH = os.path.join(WEIGHTS_DIR, 'model')
TOKENIZER_PATH = os.path.join(WEIGHTS_DIR, 'tokenizer')

os.makedirs(WEIGHTS_DIR, exist_ok=True)

label2id = {
    'LUNG_CANCER': 0,
    'NOT_LUNG_CANCER': 1,
}

id2label = {
    0: 'LUNG_CANCER',
    1: 'NOT_LUNG_CANCER',
}

model = BertForSequenceClassification.from_pretrained(CHECKPOINT_PATH, label2id=label2id, id2label=id2label)
tokenizer = BertTokenizer.from_pretrained('dmis-lab/biobert-base-cased-v1.2', use_fast=True)
model.save_pretrained(MODEL_PATH)
tokenizer.save_pretrained(TOKENIZER_PATH)

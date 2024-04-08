from transformers import BertTokenizer, BertForSequenceClassification
import os

LOCAL_MODEL_DIR = '../data/weights/biobert-pub-v6-combined-syn'
WEIGHTS_DIR = '../../app/services/inference/model'

TOKENIZER = 'dmis-lab/biobert-base-cased-v1.2'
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

model = BertForSequenceClassification.from_pretrained(
    LOCAL_MODEL_DIR, label2id=label2id, id2label=id2label)

tokenizer = BertTokenizer.from_pretrained(TOKENIZER)

model.save_pretrained(MODEL_PATH)
tokenizer.save_pretrained(TOKENIZER_PATH)

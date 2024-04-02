from transformers import BertTokenizer, BertForSequenceClassification
import os

# TODO, REPLACE 'CHECKPOINT_PATH' BY?: LOCAL_MODEL_DIR = '../data/weights'
CHECKPOINT_PATH = '../data/weights/biobert-pub-v2-syn-chunk-2024-03-17-17-12-29'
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
    CHECKPOINT_PATH, label2id=label2id, id2label=id2label)

tokenizer = BertTokenizer.from_pretrained(TOKENIZER)

model.save_pretrained(MODEL_PATH)
tokenizer.save_pretrained(TOKENIZER_PATH)

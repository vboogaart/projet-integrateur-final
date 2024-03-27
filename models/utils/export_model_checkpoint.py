from transformers import BertTokenizer, BertForSequenceClassification
import os

# TODO, REPLACE 'CHECKPOINT_PATH' BY?: LOCAL_MODEL_DIR = '../data/weights'
CHECKPOINT_PATH = 'model/biobert-pub-v2-syn-chunk-2024-03-17-17-12-29'
WEIGHTS_DIR = '../app/services/inference/model'
# TODO >>> Remove since all contained in same .zip??? <<<
MODEL_PATH = os.path.join(WEIGHTS_DIR, 'model')
# TODO >>> Remove since all contained in same .zip??? <<<
TOKENIZER_PATH = os.path.join(WEIGHTS_DIR, 'tokenizer')

# TODO >>> Remove since all contained in same .zip??? <<<
os.makedirs(WEIGHTS_DIR, exist_ok=True)

label2id = {
    'LUNG_CANCER': 0,
    'NOT_LUNG_CANCER': 1,
}

id2label = {
    0: 'LUNG_CANCER',
    1: 'NOT_LUNG_CANCER',
}

# TODO, REPLACE ALL BELOW BY?:
"""
LOCAL_MODEL_DIR: str = '../data/weights'

tokenizer = BertTokenizer.from_pretrained(LOCAL_MODEL_DIR, 
                                          use_fast=True)

config = BertConfig.from_pretrained(LOCAL_MODEL_DIR)
config.num_labels = len(class_label.names)

model = BertForSequenceClassification.from_pretrained(LOCAL_MODEL_DIR, 
                                                      config=config,
                                                      local_files_only=True, 
                                                      ignore_mismatched_sizes=True)
"""
model = BertForSequenceClassification.from_pretrained(
    CHECKPOINT_PATH, label2id=label2id, id2label=id2label)
tokenizer = BertTokenizer.from_pretrained(
    'dmis-lab/biobert-base-cased-v1.2', use_fast=True)
model.save_pretrained(MODEL_PATH)
tokenizer.save_pretrained(TOKENIZER_PATH)

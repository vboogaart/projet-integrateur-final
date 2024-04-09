from enum import Enum

class FileProcessStatus(Enum):
    WAITING_FOR_PREPROCESSING = 'Waiting for preprocessing'
    SAVING_FILE = "Preprocessing: saving-file"
    CONVERTING_FILE = "Preprocessing: converting-file-to-text"
    WORD_DOCUMENT = "Preprocessing: analysing word document"
    EXTRACT_WORD = "Preprocessing: extracting text from word document"
    SAVING_TEXT = "Preprocessing: saving extracted text"
    EXTRACTING_PDF = "Preprocessing: extracting pdf words"
    OCR = "Preprocessing: doing OCR on pdf pages"
    WAITING_FOR_TRANSLATION = 'Waiting for Translation',
    TRANSLATION = "Translation: Text data is being translated into english"
    WAITING_FOR_INFERENCE = 'Waiting for Inference'
    ATTRIBUTIONS = "Inference: fetching attributions"
    INFERENCE = "Inference: doing inference"
    LABELS = "Inference: computing labels"
    SAVING_RESULTS = "Inference: saving inference results"
    REFERENCE_SEQUENCE = "Inference: Constructing Reference Sequence"
    PACKAGING_ATTRIBUTIONS = "Inference: Packaging Attributions"
    CONSTRUCTING_ATTRIBUTES = "Inference: Constructing Attributions"
    ATTRIBUTES_NORM = "Inference: Calculating token attribution norm"
    NORMALISING_TOKENS = "Inference: Normalising tokens"
    SUCCESS = 'Success'
    NONE = ""

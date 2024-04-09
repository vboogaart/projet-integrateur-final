export enum FileProcessStatus {
  WAITING_FOR_PREPROCESSING = 'Waiting for preprocessing',
  SAVING_FILE = "Preprocessing: saving-file",
  CONVERTING_FILE = "Preprocessing: converting-file-to-text",
  WORD_DOCUMENT = "Preprocessing: analysing word document",
  EXTRACT_WORD = "Preprocessing: extracting text from word document",
  SAVING_TEXT = "Preprocessing: saving extracted text",
  EXTRACTING_PDF = "Preprocessing: extracting pdf words",
  OCR = "Preprocessing: doing OCR on pdf pages",
  WAITING_FOR_TRANSLATION = 'Waiting for Translation',
  TRANSLATION = "Translation: Text data is being translated into english",
  WAITING_FOR_INFERENCE = 'Waiting for Inference',
  ATTRIBUTIONS = "Inference: fetching attributions",
  INFERENCE = "Inference: doing inference",
  LABELS = "Inference: computing labels",
  SAVING_RESULTS = "Inference: saving inference results",
  REFERENCE_SEQUENCE = "Inference: Constructing Reference Sequence",
  PACKAGING_ATTRIBUTIONS = "Inference: Packaging Attributions",
  CONSTRUCTING_ATTRIBUTES = "Inference: Constructing Attributions",
  ATTRIBUTES_NORM = "Inference: Calculating token attribution norm",
  NORMALISING_TOKENS = "Inference: Normalising tokens",
  SUCCESS = 'Success',
  NONE=""
}

export enum FileErrorStatus {
  LANGUAGE_NOT_SUPPORTED = 'LANGUAGE_NOT_SUPPORTED',
  WRONG_PREPROCESS_JSON_FORMAT = 'WRONG_PREPROCESS_JSON_FORMAT',
  WRONG_PREPROCESS_FILE_TYPE = 'WRONG_PREPROCESS_FILE_TYPE',
  EMPTY_FILE = "EMPTY_FILE",
  BIG_FILE = "BIG_FILE",
  UNKNOWN = 'UNKNOWN',
}

export type FileStatus = FileProcessStatus | FileErrorStatus;

export const PREPROCESS_STATUSES = [
  FileProcessStatus.SAVING_FILE,
  FileProcessStatus.CONVERTING_FILE,
  FileProcessStatus.WORD_DOCUMENT,
  FileProcessStatus.EXTRACT_WORD,
  FileProcessStatus.SAVING_TEXT,
  FileProcessStatus.EXTRACTING_PDF,
  FileProcessStatus.OCR,
];

export const INFERENCE_STATUSES = [
  FileProcessStatus.ATTRIBUTIONS,
  FileProcessStatus.INFERENCE,
  FileProcessStatus.REFERENCE_SEQUENCE,
  FileProcessStatus.PACKAGING_ATTRIBUTIONS,
  FileProcessStatus.CONSTRUCTING_ATTRIBUTES,
  FileProcessStatus.ATTRIBUTES_NORM,
  FileProcessStatus.NORMALISING_TOKENS,
  FileProcessStatus.LABELS,
  FileProcessStatus.SAVING_RESULTS,
];

export const TRANSLATION_STATUSES = [
  FileProcessStatus.TRANSLATION,
];
export enum FileProcessStatus {
  IN_PREPROCESSING = 'In Preprocessing',
  WAITING_FOR_PREPROCESSING = 'Waiting for preprocessing',
  IN_INFERENCE = 'In Inference',
  WAITING_FOR_INFERENCE = 'Waiting for Inference',
  GENERATING_REPORT = 'Generating report',
  SUCCESS = 'Success',
  ATRIBUTIONS = "Inference: fetching attributions",
  INFERENCE = "Inference: doing inference",
  LABELS = "Inference: computing labels",
  SAVING_RESULTS = "Inference: saving inference results",
  SAVING_FILE = "preprocessing: saving-file",
  CONVERTING_FILE = "preprocessing: converting-file-to-text",
  WORD_DOCUMENT = "Preprocessing: analysing word document",
  EXTRACT_WORD = "Preprocessing: extracting text from word document",
  SAVING_TEXT = "Preprocessing: saving extracted text",
  EXTRACTING_PDF = "Preprocessing: extracting pdf words",
  OCR = "Preprocessing: doing OCR on pdf pages",
  NONE = "",
  REFERENCE_SEQUENCE = "Inference: Constructing Reference Sequence",
  PACKAGING_ATTRIBUTIONS = "Inference: Packaging Attributions",
  CONSTRUCTING_ATTRIBUTES = "Inference: Constructing Attributions",
  ATTRIBUTES_NORM = "Inference: Calculating token attribution norm",
  NORMALISING_TOKENS = "Inference: Normalising tokens"













}

export enum FileErrorStatus {
  LANGUAGE_NOT_SUPPORTED = 'LANGUAGE_NOT_SUPPORTED',
  WRONG_PREPROCESS_JSON_FORMAT = 'WRONG_PREPROCESS_JSON_FORMAT',
  WRONG_PREPROCESS_FILE_TYPE = 'WRONG_PREPROCESS_FILE_TYPE',
  UNKNOWN = 'UNKNOWN',
}

export type FileStatus = FileProcessStatus | FileErrorStatus;

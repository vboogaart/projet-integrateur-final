export enum FileProcessStatus {
  WAITING_FOR_PREPROCESSING = 'Waiting for preprocessing',
<<<<<<< Updated upstream
  IN_PREPROCESSING = 'In Preprocessing',
  SAVING_FILE = "Preprocessing: saving-file",
=======
  IN_INFERENCE = 'In Inference',
  WAITING_FOR_INFERENCE = 'Waiting for Inference',
  GENERATING_REPORT = 'Generating report',
  SUCCESS = 'Success',
  ATRIBUTIONS = "Inference: fetching attributions",
  INFERENCE = "Inference: doing inference",
  LABELS = "Inference: computing labels",
  SAVING_RESULTS = "Inference: saving inference results",
  SAVING_FILE = "reprocessing: saving-file",
>>>>>>> Stashed changes
  CONVERTING_FILE = "Preprocessing: converting-file-to-text",
  WORD_DOCUMENT = "Preprocessing: analysing word document",
  EXTRACT_WORD = "Preprocessing: extracting text from word document",
  SAVING_TEXT = "Preprocessing: saving extracted text",
  EXTRACTING_PDF = "Preprocessing: extracting pdf words",
  OCR = "Preprocessing: doing OCR on pdf pages",
  TRANSLATION = "Translation: Text data is being translated into english",
  WAITING_FOR_INFERENCE = 'Waiting for Inference',
  IN_INFERENCE = 'In Inference',
  ATTRIBUTIONS = "Inference: fetching attributions",
  INFERENCE = "Inference: doing inference",
  REFERENCE_SEQUENCE = "Inference: Constructing Reference Sequence",
  PACKAGING_ATTRIBUTIONS = "Inference: Packaging Attributions",
  CONSTRUCTING_ATTRIBUTES = "Inference: Constructing Attributions",
  ATTRIBUTES_NORM = "Inference: Calculating token attribution norm",
  NORMALISING_TOKENS = "Inference: Normalising tokens",
<<<<<<< Updated upstream
  LABELS = "Inference: computing labels",
  SAVING_RESULTS = "Inference: saving inference results",
  GENERATING_REPORT = 'Generating report',
  SUCCESS = 'Success',
  NONE = "",
=======
  TRANSLATION = "Translation: Text data is being translated into english"













>>>>>>> Stashed changes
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

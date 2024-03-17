export enum FileProcessStatus {
  IN_PREPROCESSING = 'In Preprocessing',
  WAITING_FOR_PREPROCESSING = 'Waiting for preprocessing',
  IN_INFERENCE = 'In Inference',
  WAITING_FOR_INFERENCE = 'Waiting for Inference',
  GENERATING_REPORT = 'Generating report',
  SUCCESS = 'Success',
}

export enum FileErrorStatus {
  LANGUAGE_NOT_SUPPORTED = 'LANGUAGE_NOT_SUPPORTED',
  WRONG_PREPROCESS_JSON_FORMAT = 'WRONG_PREPROCESS_JSON_FORMAT',
  WRONG_PREPROCESS_FILE_TYPE = 'WRONG_PREPROCESS_FILE_TYPE',
  UNKNOWN = 'UNKNOWN',
}

export type FileStatus = FileProcessStatus | FileErrorStatus;

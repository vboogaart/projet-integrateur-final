export enum FileStatus {
  IN_PREPROCESSING = 'In Preprocessing',
  WAITING_FOR_PREPROCESSING = 'Waiting for preprocessing',
  IN_INFERENCE = 'In Inference',
  WAITING_FOR_INFERENCE = 'Waiting for Inference',
  GENERATING_REPORT = 'Generating report',
  SUCCESS = 'Success',
  BROKEN_PIPE = 'ERROR',
}

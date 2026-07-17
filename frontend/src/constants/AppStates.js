export const AppState = Object.freeze({
  LANDING: 'LANDING',
  UPLOAD: 'UPLOAD',
  PROCESSING: 'PROCESSING',
  RESULT: 'RESULT'
});

export const PipelineStage = Object.freeze({
  IDLE: '',
  CV: 'CV',
  OCR: 'OCR',
  NLP: 'NLP',
  DONE: 'DONE'
});

export const LogLevel = Object.freeze({
  INFO: 'INFO',
  SUCCESS: 'SUCCESS',
  WARNING: 'WARNING',
  ERROR: 'ERROR'
});

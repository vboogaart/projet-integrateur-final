import { Injectable } from '@angular/core';
import { FileErrorStatus, FileProcessStatus, FileStatus } from "@app/classes/file-status";
import { LanguageService } from '../../services/language/language.service';
import { FileData } from '@app/classes/file';
import { Language } from '@app/classes/language';
import {Dictionary} from '@app/classes/dictionary';

@Injectable({
  providedIn: 'root'
})
export class StatusHandlerService {

  lastStatus: Dictionary<FileStatus> = {}
  currentStatus: Dictionary<FileStatus> = {}
  private queue: Dictionary<FileStatus[]> = {};

  constructor(private readonly languageService: LanguageService,) { }
/*
  """
   makes the association between a status and a state class, used for css i think
  Returns
  -------
  string
     the class of the status
  """  
  */
  setStatusClass(status: FileStatus): string {
    if (status in FileErrorStatus) {
      return 'status-error';
    }

    switch (status) {
      case FileProcessStatus.SAVING_FILE:
      case FileProcessStatus.CONVERTING_FILE:
      case FileProcessStatus.WORD_DOCUMENT:
      case FileProcessStatus.EXTRACT_WORD:
      case FileProcessStatus.SAVING_TEXT:
      case FileProcessStatus.EXTRACTING_PDF:
      case FileProcessStatus.OCR:
      case FileProcessStatus.TRANSLATION:
          return 'status-in-preprocessing';
      case FileProcessStatus.WAITING_FOR_PREPROCESSING:
          return 'status-waiting-for-preprocessing';
      case FileProcessStatus.IN_INFERENCE:
      case FileProcessStatus.ATTRIBUTIONS:
      case FileProcessStatus.INFERENCE:
      case FileProcessStatus.REFERENCE_SEQUENCE:
      case FileProcessStatus.PACKAGING_ATTRIBUTIONS:
      case FileProcessStatus.CONSTRUCTING_ATTRIBUTES:
      case FileProcessStatus.ATTRIBUTES_NORM:
      case FileProcessStatus.NORMALISING_TOKENS:
      case FileProcessStatus.LABELS:
      case FileProcessStatus.SAVING_RESULTS:
          return 'status-in-inference';
      case FileProcessStatus.WAITING_FOR_INFERENCE:
          return 'status-waiting-for-inference';
      case FileProcessStatus.GENERATING_REPORT:
          return 'status-generating-report';
      case FileProcessStatus.SUCCESS:
          return 'status-success';
      default:
          return '';
  }
  }
/*
  """
   Checks if a status indicates whether it is in progress 
  Returns
  -------
  boolean
  whether the status indicates that the task is in progress
  """  
  */
  isInProgress(status: FileStatus): boolean {
    return status === FileProcessStatus.WAITING_FOR_PREPROCESSING ||
           status === FileProcessStatus.WAITING_FOR_INFERENCE ||
           status === FileProcessStatus.SAVING_FILE ||
           status === FileProcessStatus.CONVERTING_FILE ||
           status === FileProcessStatus.WORD_DOCUMENT ||
           status === FileProcessStatus.EXTRACT_WORD ||
           status === FileProcessStatus.SAVING_TEXT ||
           status === FileProcessStatus.REFERENCE_SEQUENCE ||
           status === FileProcessStatus.PACKAGING_ATTRIBUTIONS ||
           status === FileProcessStatus.CONSTRUCTING_ATTRIBUTES ||
           status === FileProcessStatus.EXTRACTING_PDF ||
           status === FileProcessStatus.OCR ||
           status === FileProcessStatus.ATTRIBUTIONS ||
           status === FileProcessStatus.INFERENCE ||
           status === FileProcessStatus.LABELS ||
           status === FileProcessStatus.SAVING_RESULTS ||
           status === FileProcessStatus.ATTRIBUTES_NORM ||
           status === FileProcessStatus.NORMALISING_TOKENS ||
           status === FileProcessStatus.IN_INFERENCE ||
           status === FileProcessStatus.TRANSLATION ||
           status === FileProcessStatus.GENERATING_REPORT;
  }
/*
  """
   puts a new status in the queue 
  Returns
  -------
  void
  """  
  */
  updateStatus(id: string, newStatus: FileStatus): void {
    if (newStatus === FileProcessStatus.SUCCESS){
      if (this.queue.hasOwnProperty(id)) this.deleteProgressTracker(id)
      this.lastStatus[id] = newStatus
      return
    }
    if (!this.queue.hasOwnProperty(id)) {
      this.queue[id] = []
      this.currentStatus[id] = FileProcessStatus.NONE
      this.lastStatus[id] = FileProcessStatus.NONE
    }
    if (newStatus !== this.currentStatus[id]) this.queue[id].push(newStatus);
  }
/*
  """
   Deletes the unnecesary data if task is complete
  Returns
  -------
  void
  """  
  */
  deleteProgressTracker(id: string): void {
      delete this.queue[id]
      delete this.currentStatus[id]
  }
/*
  """
   Returns the status of the task
  Returns
  -------
  string
      status of the task
  """  
  */
  getStatus(id: string): string {
    if (!this.currentStatus.hasOwnProperty(id) && this.lastStatus.hasOwnProperty(id)) return this.lastStatus[id];
      
    return this.currentStatus[id];
  }

/*
  """
   processes the next task status in the queue
  Returns
  -------
  string
      status class
  """  
  */
processQueue(id: string): void {
    if (this.queue.hasOwnProperty(id) &&  this.queue[id].length > 0) {
      const newStatus = this.queue[id].shift()
      
    if (newStatus) { 
        this.lastStatus[id] = this.currentStatus[id]
        this.currentStatus[id] = newStatus;
      } 
    }
  }
  isFrenchLanguage(): boolean {
    return this.languageService.getLanguage() === Language.FR;
  }
  
  isFinalReportDownloadAvailable(file: FileData): boolean {
    return file.status === FileProcessStatus.SUCCESS;
  }

  isPreprocessDownloadAvailable(file: FileData): boolean {
    return !(file.status in FileErrorStatus) && 
        this.getTaskStatusId(file.status) > 
        this.getTaskStatusId(FileProcessStatus.TRANSLATION);
  }
  /*
  """
   returns the the css class associated with the status
  Returns
  -------
  string
      status class
  """  
  */
  getTaskStatusId(fileStatus: FileStatus): string {
    if (fileStatus in FileErrorStatus) {
      return '';
    }

    switch (fileStatus) {
      case FileProcessStatus.WAITING_FOR_PREPROCESSING:
          return '1';
      case FileProcessStatus.SAVING_FILE:
      case FileProcessStatus.CONVERTING_FILE:
      case FileProcessStatus.WORD_DOCUMENT:
      case FileProcessStatus.EXTRACT_WORD:
      case FileProcessStatus.SAVING_TEXT:
      case FileProcessStatus.EXTRACTING_PDF:
      case FileProcessStatus.OCR:
      case FileProcessStatus.TRANSLATION:
          return '2';
      case FileProcessStatus.WAITING_FOR_INFERENCE:
      case FileProcessStatus.ATTRIBUTIONS:
      case FileProcessStatus.INFERENCE:
      case FileProcessStatus.REFERENCE_SEQUENCE:
      case FileProcessStatus.PACKAGING_ATTRIBUTIONS:
      case FileProcessStatus.CONSTRUCTING_ATTRIBUTES:
      case FileProcessStatus.LABELS:
      case FileProcessStatus.ATTRIBUTES_NORM:
      case FileProcessStatus.NORMALISING_TOKENS:
          return '3';
      case FileProcessStatus.IN_INFERENCE:
      case FileProcessStatus.GENERATING_REPORT:
          return '4';
      default:
          console.log(`Unknown status: ${fileStatus}`);
          return '5';
  }
  }
   /*
  """
   returns icon for the status 
  Returns
  -------
  string
      icon name
  """  
  */

  getIconForStatus(status: FileStatus): string {

    if (status in FileErrorStatus) {
      return 'error';
    }

    switch (status) {
      case FileProcessStatus.SUCCESS:
        return 'check_circle';
      default:
        return 'cog';
    }
  }

}



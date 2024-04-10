import { Injectable } from '@angular/core';
import { FileErrorStatus, FileProcessStatus, FileStatus, INFERENCE_STATUSES, PREPROCESS_STATUSES, TRANSLATION_STATUSES } from "@app/classes/file-status";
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
  Makes the association between a status and a state class.
  Returns
  -------
  string
     the class of the status
  """  
  */
  setStatusClass(fileStatus: FileStatus): string {
    if (fileStatus in FileErrorStatus) {
      return 'status-error';
    }

    if (fileStatus === FileProcessStatus.WAITING_FOR_PREPROCESSING) {
      return 'status-waiting-for-preprocessing';
    }

    if (PREPROCESS_STATUSES.includes(fileStatus as FileProcessStatus)) {
      return 'status-in-preprocessing';
    }

    if (fileStatus === FileProcessStatus.WAITING_FOR_TRANSLATION){
      return 'status-waiting-for-translation';
    }
    
    if(TRANSLATION_STATUSES.includes(fileStatus as FileProcessStatus)) {
      return 'status-translate';
    }

    if (fileStatus === FileProcessStatus.WAITING_FOR_INFERENCE){
      return 'status-waiting-for-inference';
    }
    
    if (INFERENCE_STATUSES.includes(fileStatus as FileProcessStatus)) {
      return 'status-in-inference';
    }

    if (fileStatus === FileProcessStatus.SUCCESS) {
      return 'status-success';
    }

    return '';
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
           status === FileProcessStatus.WAITING_FOR_TRANSLATION ||
           PREPROCESS_STATUSES.includes(status as FileProcessStatus) ||
           INFERENCE_STATUSES.includes(status as FileProcessStatus) ||
           TRANSLATION_STATUSES.includes(status as FileProcessStatus);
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
      if (this.queue.hasOwnProperty(id)) {
        this.deleteProgressTracker(id)
      }
      this.lastStatus[id] = newStatus
      return
    }

    if (!this.queue.hasOwnProperty(id)) {
      this.queue[id] = []
      this.currentStatus[id] = FileProcessStatus.NONE
      this.lastStatus[id] = FileProcessStatus.NONE
    }

    if (newStatus !== this.currentStatus[id]) {
      this.queue[id].push(newStatus);
    }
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
    if (!this.currentStatus.hasOwnProperty(id) && this.lastStatus.hasOwnProperty(id)) {
      return this.lastStatus[id];
    }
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

    if (fileStatus === FileProcessStatus.WAITING_FOR_PREPROCESSING) {
      return '1';
    }

    if (PREPROCESS_STATUSES.includes(fileStatus as FileProcessStatus)) {
      return '2';
    }

    if (fileStatus === FileProcessStatus.WAITING_FOR_TRANSLATION ||
        TRANSLATION_STATUSES.includes(fileStatus as FileProcessStatus)
      ) {
      return '3';
    }
    
    if (fileStatus === FileProcessStatus.WAITING_FOR_INFERENCE ||
        INFERENCE_STATUSES.includes(fileStatus as FileProcessStatus)) {
      return '4';
    }

    if (fileStatus === FileProcessStatus.SUCCESS) {
      return '5';
    }
    
    console.log(`Unknown status: ${fileStatus}`);
    return '-';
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
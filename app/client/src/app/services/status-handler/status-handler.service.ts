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
      case FileProcessStatus.IN_PREPROCESSING:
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
    return status === FileProcessStatus.IN_PREPROCESSING ||
           status === FileProcessStatus.WAITING_FOR_PREPROCESSING ||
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
      case FileProcessStatus.IN_PREPROCESSING:
      case FileProcessStatus.SAVING_FILE:
      case FileProcessStatus.CONVERTING_FILE:
      case FileProcessStatus.WORD_DOCUMENT:
      case FileProcessStatus.EXTRACT_WORD:
      case FileProcessStatus.SAVING_TEXT:
      case FileProcessStatus.EXTRACTING_PDF:
      case FileProcessStatus.OCR:
<<<<<<< Updated upstream
      case FileProcessStatus.TRANSLATION:
=======
        case FileProcessStatus.TRANSLATION:
>>>>>>> Stashed changes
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

<<<<<<< Updated upstream
   /*
  """
   returns the text asscociated for the status and the user language
  Returns
  -------
  string
      status text
  """  
  */
  // TODO: Change this to use the translation service
  private getStatusText(status: FileStatus): string {
    
    switch (status) {
      case FileProcessStatus.IN_PREPROCESSING:
        if (this.isFrenchLanguage()) return 'En prétraitement...';
        return 'In preprocessing...';
      case FileProcessStatus.SAVING_FILE:
        if (this.isFrenchLanguage()) return 'Prétraitement: sauvegarde des fichiers';
        return FileProcessStatus.SAVING_FILE;
      case FileProcessStatus.CONVERTING_FILE:
        if (this.isFrenchLanguage()) return 'Prétraitement: convertissement des fichiers en texte';
        return FileProcessStatus.CONVERTING_FILE;
      case FileProcessStatus.WORD_DOCUMENT:
          if (this.isFrenchLanguage()) return 'Prétraitement: Analyse du document Word';
          return FileProcessStatus.WORD_DOCUMENT;
      case FileProcessStatus.WORD_DOCUMENT:
            if (this.isFrenchLanguage()) return 'En inférence...';
            return 'In inference...';
      case FileProcessStatus.OCR:
        if (this.isFrenchLanguage()) return "Prétraitement: Reconnaissance Optique de Caractères";
        return 'Preprocessing: doing OCR on pdf pages';
      case FileProcessStatus.EXTRACTING_PDF:
          if (this.isFrenchLanguage()) return "Prétraitement: Extraction des mots du fichier pdf";
          return 'Preprocessing: extracting pdf words';
      case FileProcessStatus.TRANSLATION:
          if (this.isFrenchLanguage()) return "Translation: Texte en cours de traduction en anglais";
          return 'Translation: Text data is being translated into english';
      case FileProcessStatus.LABELS:
            if (this.isFrenchLanguage()) return "Inférence: calculs des labels";
            return 'Inference: computing labels';
      case FileProcessStatus.ATTRIBUTIONS:
              if (this.isFrenchLanguage()) return "Inférence: calculs des attributions";
              return 'Inference: fetching attributions';
      case FileProcessStatus.SAVING_RESULTS:
                if (this.isFrenchLanguage()) return "Inférence: sauvegarde des résultats de l'inference";
                return 'Inference: saving inference results';
      case FileProcessStatus.ATTRIBUTES_NORM:
          if (this.isFrenchLanguage()) return "Inférence: calcul de la norme d'attribution";
          return 'Inference: Calculating token attribution norm';
      case FileProcessStatus.NORMALISING_TOKENS:
          if (this.isFrenchLanguage()) return "Inférence: normalisation des tokens";
          return 'Inference: Normalising tokens';
      case FileProcessStatus.INFERENCE:
            if (this.isFrenchLanguage()) return "Inférence: éxécution de l'inférence";
            return 'Inference: making inference';
      case FileProcessStatus.EXTRACT_WORD:
            if (this.isFrenchLanguage()) return "Prétraitement: Analyse du document Word";
            return 'Preprocessing: analysing word document';
      case FileProcessStatus.WAITING_FOR_INFERENCE:
        if (this.isFrenchLanguage()) return 'En attente d\'inférence...';
        return 'Waiting for inference...';
      case FileProcessStatus.GENERATING_REPORT:
        if (this.isFrenchLanguage()) return 'Génération du rapport...';
        return 'Generating report...';
      case FileProcessStatus.SUCCESS:
        if (this.isFrenchLanguage()) return 'Succès';
        return 'Success';
      case FileProcessStatus.REFERENCE_SEQUENCE:
        if (this.isFrenchLanguage()) return 'Inférence: Construction de la séquence de référence';
        return 'Inference: Constructing Reference Sequence';
      case FileProcessStatus.PACKAGING_ATTRIBUTIONS:
        if (this.isFrenchLanguage()) return 'Inférence: Emballage des attributions';
        return 'Inference: Packaging Attributions';
      case FileProcessStatus.CONSTRUCTING_ATTRIBUTES:
        if (this.isFrenchLanguage()) return 'Inférence: Construction des attributions';
        return 'Inference: Constructing Attributions';
      case FileErrorStatus.LANGUAGE_NOT_SUPPORTED:
        if (this.isFrenchLanguage()) return 'Erreur: Language non supporté';
        return 'Error: Language not supported';
      case FileErrorStatus.WRONG_PREPROCESS_JSON_FORMAT:
        if (this.isFrenchLanguage()) return "Erreur: JSON n'a pas le bon format";
        return "Error: JSON does not have the correct format";
      case FileErrorStatus.WRONG_PREPROCESS_FILE_TYPE:
        if (this.isFrenchLanguage()) return "Erreur: Le fichier prétraité n'a pas le bon type";
        return 'Error: The preprocessed file is not in a supported format';
      case FileErrorStatus.UNKNOWN:
        if (this.isFrenchLanguage()) return 'Erreur: Inconnue';
        return 'Error: Unknown';
      
      default:
        return '';
    }
  }
=======
>>>>>>> Stashed changes
}



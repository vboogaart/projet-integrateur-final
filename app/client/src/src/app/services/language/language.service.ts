import { Injectable } from '@angular/core';
import { Language } from '@app/classes/language';
import { StorageManagerService } from '../storage-manager/storage-manager.service';
import { StorageKeys } from '@app/classes/storage-keys';


@Injectable({
  providedIn: 'root',
})
export class LanguageService {
  private language: Language;
  private defaultLanguage: Language = Language.EN; // English by default

  constructor() {
    this.language = this.getStorageRichPresence();
  }

  private getStorageRichPresence(): Language {
    const richPresence: string | null = StorageManagerService.getItem(StorageKeys.LANGUAGE);
    return richPresence ? richPresence as Language : this.defaultLanguage;
  }

  setLanguage(language: Language): void {
    this.language = language;
    StorageManagerService.setItem(StorageKeys.LANGUAGE, language);
  }

  getLanguage(): Language {
    return this.language;
  }
}

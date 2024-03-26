import { Component, OnInit } from '@angular/core';
import { TranslateService } from '@ngx-translate/core';
import { StorageManagerService } from '@app/services/storage-manager/storage-manager.service';
import { StorageKeys } from '@app/classes/storage-keys';

@Component({
  selector: 'app-language-selector',
  templateUrl: './language-selector.component.html',
  styleUrls: ['./language-selector.component.scss']
})
export class LanguageSelectorComponent implements OnInit {
  supportedLanguages = ['English', 'Français'];
  
  constructor(private translateService: TranslateService) {
    this.translateService.addLangs(this.supportedLanguages);
    this.translateService.setDefaultLang('en');

    const browserLang = StorageManagerService.getItem(StorageKeys.LANGUAGE)?.toLocaleLowerCase() || 'en';
    this.translateService.use(browserLang);
  }

  selectLanguage(event: Event): void {
    let language = (event.target as HTMLSelectElement).value;
    language = language === 'English' ? 'en' : 'fr';
    this.translateService.use(language);   
    StorageManagerService.setItem(StorageKeys.LANGUAGE, language.toUpperCase());
  }

  ngOnInit(): void {
    this.supportedLanguages = [
      this.translateService.currentLang === 'en' ? 'English' : 'Français',
      this.translateService.currentLang === 'en' ? 'Français' : 'English'
    ]
  }
}

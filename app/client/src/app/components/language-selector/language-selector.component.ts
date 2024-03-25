import { Component, OnInit } from '@angular/core';
import { TranslateService } from '@ngx-translate/core';

@Component({
  selector: 'app-language-selector',
  templateUrl: './language-selector.component.html',
  styleUrls: ['./language-selector.component.scss']
})
export class LanguageSelectorComponent implements OnInit {

  supportedLanguages = ['en', 'fr'];
    constructor(private translateService: TranslateService) {
        this.translateService.addLangs(this.supportedLanguages);
        this.translateService.setDefaultLang('en');

        const browserLang = this.translateService.getBrowserLang() || 'en';
        this.translateService.use(browserLang);
    }

    selectLanguage(event: Event): void {
        const language = (event.target as HTMLSelectElement).value;
        this.translateService.use(language);      
    }

  ngOnInit(): void {
  }

}

// import { HttpErrorResponse } from '@angular/common/http';
import { Component, OnInit } from '@angular/core';
import { FormControl, Validators } from '@angular/forms';
import { Language } from '@app/classes/language';
import { AuthService } from '@app/services/authentication/auth.service';
import { LanguageService } from '@app/services/language/language.service';
import { PreprocessService } from '@app/services/preprocess/preprocess.service';
import { ReportService } from '@app/services/report/report.service';
import { StorageService } from '@app/services/storage/storage.service';

@Component({
  selector: 'app-homepage',
  templateUrl: './homepage.component.html',
  styleUrls: ['./homepage.component.scss'],
})
export class HomepageComponent implements OnInit {
  displayFrench: boolean = false;
  displayController = {
    LOGIN: {
      EMAIL: {
        LABEL: {
          EN: 'Email',
          FR: 'Courriel',
        },
      },
      PASSWORD: {
        LABEL: {
          EN: 'Password',
          FR: 'Mot de passe',
        },
        HIDE: {
          AREA_LABEL: {
            EN: 'Hide password',
            FR: 'Cacher le mot de passe',
          }
        },
      }
    }
  }
  hidePassword = true;

  constructor(
    private readonly authService: AuthService,
    private readonly storageService: StorageService,
    private readonly preprocessService: PreprocessService,
    private readonly reportService: ReportService,
    private readonly languageService: LanguageService,
  ) {
    this.refreshDisplayLanguage();
  }

  private refreshDisplayLanguage(): void {
    this.displayFrench = this.languageService.getLanguage() === Language.FR;
  }

  ngOnInit(): void {
    // Examples for login
    const username = "brainInnov"; // health
    const password = 'test';
    this.authService.login({username, password})
  }

  switchHiddenPassword(): void {
    this.hidePassword = !this.hidePassword;
  }

  email = new FormControl('', [Validators.required, Validators.email]);
  password = new FormControl('', [Validators.required]);

  getEmailErrorMessage() {
    if (!this.email.hasError('required') && !this.email.hasError('email')) return;
    return this.displayFrench ? 'Courriel invalide' : 'Invalid email';
  }

  getPasswordErrorMessage() {
    if (!this.password.hasError('required')) return;
    return this.displayFrench ? 'Mot de passe invalide' : 'Invalid password';
  }

  // public test() {
  //   const data_id = 1;

  //   // Examples for storage service
  //   this.storageService.getFiles();

  //   // Examples for preprocess service
  //   this.preprocessService.getRawData(data_id).subscribe({
  //     next: (data: unknown) => { console.log(data);},
  //     error: (e: unknown) => { console.error(e);},
  //   });

  //   const rawData = {data: "test", date: new Date()};
  //   this.preprocessService.sendData(rawData).subscribe({
  //     next: (response: string) => { console.log(response);},
  //     error: (e: HttpErrorResponse) => { console.error(e);},
  //   });
  //   // Examples for report service
  //   this.reportService.getReport(1).subscribe({
  //     next: (data: unknown) => { console.log(data);},
  //     error: (e: unknown) => { console.error(e);},
  //   });

  //   this.reportService.getReports().subscribe({
  //     next: (data: unknown) => { console.log(data);},
  //     error: (e: unknown) => { console.error(e);},
  //   });

  //   this.reportService.addCommentToReport(data_id, "This is a comment!").subscribe({
  //     next: (data: unknown) => { console.log(data);},
  //     error: (e: unknown) => { console.error(e);},
  //   });
  // }
}

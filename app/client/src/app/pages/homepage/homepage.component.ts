// import { HttpErrorResponse } from '@angular/common/http';
import { Component, ElementRef, OnInit, ViewChild, HostListener } from '@angular/core';
import { FormControl, Validators } from '@angular/forms';
import { Router } from '@angular/router';
import { Credentials } from '@app/classes/credentials';
import { Language } from '@app/classes/language';
import { __Routes } from '@app/classes/routes';
import { AppRoutingModule } from '@app/modules/app-routing.module';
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
    private readonly router: AppRoutingModule,
  ) {
    this.refreshDisplayLanguage();
  }

  @ViewChild('logo', { static: true }) logoElement!: ElementRef;

  private refreshDisplayLanguage(): void {
    this.displayFrench = this.languageService.getLanguage() === Language.FR;
  }

  ngOnInit(): void {
    // Examples for login
    // const email = "brainInnov"; // health
    // const password = 'test';
    // this.authService.login({email, password})
  }

  switchHiddenPassword(): void {
    this.hidePassword = !this.hidePassword;
  }

  email = new FormControl('', Validators.required);
  password = new FormControl('', [Validators.required]);

  getEmailErrorMessage() {
    if (!this.email.hasError('required') && !this.email.hasError('email')) return;
    return this.displayFrench ? 'Courriel invalide' : 'Invalid email';
  }

  getPasswordErrorMessage() {
    if (!this.password.hasError('required')) return;
    return this.displayFrench ? 'Mot de passe invalide' : 'Invalid password';
  }

  submitLogin() {
    const userCreds = {
      email: this.email.value,
      password: this.password.value,
    } as Credentials;

    if (!this.isValidLogin(userCreds)) return;

    this.authService.login(userCreds);

    if (!this.authService.isAuthenticated$) return;

    this.router.navigate(__Routes.DASHBOARD);
  }

  private isValidLogin(credentials: Credentials, enforceRegex: boolean = false): boolean {
    const emailRegex = /^[a-zA-Z0-9._-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,6}$/;
    const passwordRegex = /^(?=.*[A-Za-z])(?=.*\d)[A-Za-z\d]{8,}$/;

    if (enforceRegex) {
      return credentials.email != null && emailRegex.test(credentials.email) && credentials.password != null && passwordRegex.test(credentials.password) && this.email.valid && this.password.valid;
    }
    return this.email.valid && this.password.valid;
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

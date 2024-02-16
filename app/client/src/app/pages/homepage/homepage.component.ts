// import { HttpErrorResponse } from '@angular/common/http';
import { Component, ElementRef, OnInit, ViewChild, HostListener } from '@angular/core';
import { FormControl, Validators } from '@angular/forms';
import { Router, RouterModule } from '@angular/router';
import { Credentials } from '@app/classes/credentials';
import { Language } from '@app/classes/language';
import { __Routes } from '@app/classes/routes';
import { StorageKeys } from '@app/classes/storage-keys';
import { AppRoutingModule } from '@app/modules/app-routing.module';
import { AuthService } from '@app/services/authentication/auth.service';
import { LanguageService } from '@app/services/language/language.service';
import { PreprocessService } from '@app/services/preprocess/preprocess.service';
import { ReportService } from '@app/services/report/report.service';
import { StorageManagerService } from '@app/services/storage-manager/storage-manager.service';
import { StorageService } from '@app/services/storage/storage.service';
import { Subscription, take } from 'rxjs';

@Component({
  selector: 'app-homepage',
  templateUrl: './homepage.component.html',
  styleUrls: ['./homepage.component.scss'],
})
export class HomepageComponent implements OnInit {
  displayController = {
    LOGIN: {
      USERNAME: {
        LABEL: {
          EN: 'Username',
          FR: "Nom d'utilisateur",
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
  ) {}

  isFrenchLanguage(): boolean {
    return this.languageService.getLanguage() === Language.FR;
  }

  toggleLanguage(): void {
    this.languageService.setLanguage(this.languageService.getLanguage() === Language.FR ? Language.EN : Language.FR);
  }

  ngOnInit(): void {
    this.username.setValue(HomepageComponent.getCredentialsRichPresence());
  }

  switchHiddenPassword(): void {
    this.hidePassword = !this.hidePassword;
  }

  username = new FormControl('', Validators.required);
  password = new FormControl('', [Validators.required]);

  isValidLoginButton(): boolean {
    return this.username.valid && this.password.valid;
  }

  getUsernameErrorMessage() {
    if (!this.username.hasError('required') && !this.username.hasError('username')) return;
    return this.isFrenchLanguage() ? 'Courriel invalide' : 'Invalid username';
  }

  getPasswordErrorMessage() {
    if (!this.password.hasError('required')) return;
    return this.isFrenchLanguage() ? 'Mot de passe invalide' : 'Invalid password';
  }

  logout() {
    throw new Error('Method not implemented.');
  }

  submitLogin() {
    const userCreds = {
      username: this.username.value,
      password: this.password.value,
    } as Credentials;

    if (!this.isValidLogin(userCreds)) return;

    this.authService.isAuthenticated$
      .pipe(take(2)) // get current val and next
      .subscribe((isAuthenticated: boolean) => {
        if (isAuthenticated) {
          this.router.navigate(__Routes.DASHBOARD);
        }
      });

    this.authService.login(userCreds);
  }

  private static getCredentialsRichPresence(): string {
    return StorageManagerService.getItem(StorageKeys.USERNAME) ?? '';
  }

  private saveCredentials(): void {
    StorageManagerService.setItem(StorageKeys.USERNAME, String(this.username.value));
  }

  private isValidLogin(credentials: Credentials, enforceRegex: boolean = false): boolean {
    const passwordRegex = /^(?=.*[A-Za-z])(?=.*\d)[A-Za-z\d]{8,}$/;

    if (enforceRegex) {
      return credentials.username != null && credentials.password != null && passwordRegex.test(credentials.password) && this.username.valid && this.password.valid;
    }
    return this.username.valid && this.password.valid;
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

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
import { ReportService } from '@app/services/report/report.service';
import { StorageManagerService } from '@app/services/storage-manager/storage-manager.service';
import { StorageService } from '@app/services/storage/storage.service';
import { TranslateService } from '@ngx-translate/core';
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
  submitLoginClicked = false;
  areCredentialsValid = false;

  constructor(
    private readonly authService: AuthService,
    private readonly storageService: StorageService,
    private readonly reportService: ReportService,
    private readonly languageService: LanguageService,
    private readonly router: AppRoutingModule,
    private translateService: TranslateService,
  ) {}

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
    return this.translateService.instant('auth.invalidUsername');
  }

  getPasswordErrorMessage() {
    if (!this.password.hasError('required')) return;
    return this.translateService.instant('auth.invalidPassword');
  }

  logout() {
    throw new Error('Method not implemented.');
  }

  submitLogin() {
    const userCreds = {
      username: this.username.value,
      password: this.password.value,
    } as Credentials;

    this.submitLoginClicked = true;

    if (!this.isValidLogin(userCreds)) return;

    this.authService.isAuthenticated$
      .pipe(take(2)) // get current val and next
      .subscribe((isAuthenticated: boolean) => {
        if (isAuthenticated) {
          this.router.navigate(__Routes.DASHBOARD);
          this.areCredentialsValid = true;
        }
        else {
          this.areCredentialsValid = false;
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
}

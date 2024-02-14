import { Component, OnInit } from "@angular/core";
import { AppRoutingModule } from "@app/modules/app-routing.module";
import { LanguageService } from '../../services/language/language.service';
import { AuthService } from "@app/services/authentication/auth.service";
import { __Routes } from "@app/classes/routes";
import { take } from "rxjs";
import { Language } from "@app/classes/language";
import { FileStatus } from "@app/classes/file-status";
import { File } from "@app/classes/file";

@Component({
  selector: 'app-dashboard',
  templateUrl: './dashboard.component.html',
  styleUrls: ['./dashboard.component.scss'],
})
export class DashboardComponent implements OnInit {
  constructor(
    private readonly router: AppRoutingModule,
    private readonly languageService: LanguageService,
    private readonly authService: AuthService,
  ) {
    // TODO link this... this.checkAuthentication();
  }

  FILES = [
    {
      name: 'file1.pdf',
      uploadedDate: new Date(),
      size: 120,
      status: FileStatus.IN_PREPROCESSING,
    } as File,
    {
      name: 'file2.pdf',
      uploadedDate: new Date(),
      size: 240,
      status: FileStatus.WAITING_FOR_INFERENCE,
    } as File,
    {
      name: 'file3.pdf',
      uploadedDate: new Date(),
      size: 70,
      status: FileStatus.GENERATING_REPORT,
    } as File,
    {
      name: 'file4.pdf',
      uploadedDate: new Date(),
      size: 500,
      status: FileStatus.SUCCESS,
    } as File,
    {
      name: 'theChosenOne.pdf',
      uploadedDate: new Date(),
      size: 12000,
      status: FileStatus.BROKEN_PIPE,
    } as File,
  ]

  setStatusClass(status: FileStatus): string {
    switch (status) {
      case FileStatus.IN_PREPROCESSING:
        return 'status-in-preprocessing';
      case FileStatus.WAITING_FOR_INFERENCE:
        return 'status-waiting-for-inference';
      case FileStatus.GENERATING_REPORT:
        return 'status-generating-report';
      case FileStatus.SUCCESS:
        return 'status-success';
      case FileStatus.BROKEN_PIPE:
        return 'status-error';
      default:
        return '';
    }
  }

  printFileStatus(status: FileStatus): string {
    switch (status) {
      case FileStatus.IN_PREPROCESSING:
        if (this.isFrenchLanguage()) return 'En prétraitement...';
        return 'In preprocessing...';
      case FileStatus.WAITING_FOR_INFERENCE:
        if (this.isFrenchLanguage()) return 'En attente d\'inférence...';
        return 'Waiting for inference...';
      case FileStatus.GENERATING_REPORT:
        if (this.isFrenchLanguage()) return 'Génération du rapport...';
        return 'Generating report...';
      case FileStatus.SUCCESS:
        if (this.isFrenchLanguage()) return 'Succès';
        return 'Success';
      case FileStatus.BROKEN_PIPE:
        if (this.isFrenchLanguage()) return 'Erreur';
        return 'Error';
      default:
        return '';
    }
  }

  convertDateToString(date: Date): string {
    const month = date.getMonth() + 1;
    const year = date.getFullYear();
    const day = date.getDate();
    const sep = '-';

    const zeroOverflowMonthThreshold = 10;
    const isNeedingZeroOverflow = month < zeroOverflowMonthThreshold;

    return year + sep + (isNeedingZeroOverflow ? '0' + month : month) + sep + day;
  }

  checkAuthentication() {
    this.authService.isAuthenticated$
      .pipe(take(1))
      .subscribe((isAuthenticated: boolean) => {
        if (!isAuthenticated) {
          this.logout();
        }
      });
  }

  ngOnInit(): void {

  }

  isFrenchLanguage(): boolean {
    return this.languageService.getLanguage() === Language.FR;
  }

  logout(): void {
    // this.authService.logout();
    this.router.navigate(__Routes.HOME);
  }
}

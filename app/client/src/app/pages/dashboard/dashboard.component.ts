import { Component, ElementRef, OnInit, ViewChild } from "@angular/core";
import { AppRoutingModule } from "@app/modules/app-routing.module";
import { LanguageService } from '../../services/language/language.service';
import { AuthService, Role } from "@app/services/authentication/auth.service";
import { __Routes } from "@app/classes/routes";
import { Observable, Subject, Subscription, map, startWith, take } from "rxjs";
import { Language } from "@app/classes/language";
import { FileErrorStatus, FileProcessStatus, FileStatus } from "@app/classes/file-status";
import { FileData } from "@app/classes/file";
import { trigger, transition, style, animate, query, stagger } from '@angular/animations';
import { FormControl } from "@angular/forms";
import { StorageService } from '@app/services/storage/storage.service';
import { FileDownloads } from "@app/classes/file-downloads";
import { SnackbarService } from '@app/services/snackbar/snackbar.service';
import { timer } from "rxjs";
import { MatDialog } from "@angular/material/dialog";
import { CommentDialogComponent } from "@app/components/comment-dialog/comment-dialog.component";
import { ReportService } from "@app/services/report/report.service";
import { TranslateService } from "@ngx-translate/core";
import { ConfirmationDialogComponent } from "@app/components/confirmation-dialog/confirmation-dialog.component";

const TIME_INTERVAL = 10 * 1000;
@Component({
  selector: 'app-dashboard',
  templateUrl: './dashboard.component.html',
  styleUrls: ['./dashboard.component.scss'],
  animations: [
    trigger('tileAnimation', [
      transition('* => *', [
        query(':enter', [
          style({ opacity: 0 }),
          stagger('150ms', [
            animate('0.5s ease-in', style({ opacity: 1 })),
          ]),
        ], { optional: true }),
      ]),
    ]),
  ],
})
export class DashboardComponent implements OnInit {
  @ViewChild('downloadAnchor') downloadAnchor!: ElementRef;
  
  search = new FormControl<string | FileData>('');
  filteredFiles: Observable<FileData[]>= new Observable<FileData[]>();
  viewModelText: string = '';
  originalViewModelText: string = this.getViewModel();
  isGridView: boolean = false;
  displayedColumns: string[] = ['id', 'author', 'name', 'uploadedDate', 'size', 'status', 'download', 'comment', 'delete'];
  FILES: FileData[] = [];

  private typeWriterInterval: any;

  SUPPORTED_FILES: string[] = [
    'application/pdf',
    'application/vnd.openxmlformats-officedocument.wordprocessingml.document',
    'application/json',
  ];

  constructor(
    private readonly router: AppRoutingModule,
    private readonly languageService: LanguageService,
    public readonly authService: AuthService,
    private readonly storageService: StorageService,
    private readonly snackbarService: SnackbarService,
    private readonly reportService: ReportService,
    private readonly dialog: MatDialog,
    private readonly translateService: TranslateService,
  ) {
    // TODO link this... this.checkAuthentication();
    timer(0, TIME_INTERVAL).subscribe(() => {this.refreshData();});
    this.originalViewModelText = this.translateService.instant('brainInnovAgent');

    this.FILES.sort((a: FileData, b: FileData): number => b.id < a.id ? -1 : 1);
    this.filteredFiles = this.search.valueChanges.pipe(
      startWith(''),
      map(value => {
        const name = typeof value === 'string' ? value : value?.name;
        return name ? this.filter(name) : this.FILES.slice();
      }),
    );
  }
  
  ngAfterViewInit() {
    this.animateRoleText();
  }

  animateRoleText() {
    clearInterval(this.typeWriterInterval);
    this.viewModelText = '';
    let i = 0;
    const speed = 250;

    const typeWriter = () => {
        if (i < this.originalViewModelText.length) {
          this.viewModelText += this.originalViewModelText.charAt(i++);
        } else {
          clearInterval(this.typeWriterInterval);
        }
    };

    this.typeWriterInterval = setInterval(typeWriter, speed);
  }

  getViewModel(): string {
    switch (this.authService.role) {
      case Role.BrainInnov:
        return this.translateService.instant('agent.brainInnov');
      default:
        return this.translateService.instant('agent.health');
    }
  }

  toggleLanguage(): void { // TODO refactor this, duplicata, in a component, but for now it's OK
    // this.languageService.setLanguage(this.languageService.getLanguage() === Language.FR ? Language.EN : Language.FR);
    this.originalViewModelText = this.getViewModel();
    clearInterval(this.typeWriterInterval);
    this.animateRoleText();
  }

  setStatusClass(status: FileStatus): string {
    if (status in FileErrorStatus) {
      return 'status-error';
    }

    switch (status) {
      case FileProcessStatus.IN_PREPROCESSING:
        return 'status-in-preprocessing';
      case FileProcessStatus.WAITING_FOR_PREPROCESSING:
        return 'status-waiting-for-preprocessing';
      case FileProcessStatus.IN_INFERENCE:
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

  clearSearch() {
    this.search.reset();
    this.search.setValue('');
  }

  isInProgress(status: FileStatus): boolean {
    return status === FileProcessStatus.IN_PREPROCESSING ||
           status === FileProcessStatus.WAITING_FOR_PREPROCESSING ||
           status === FileProcessStatus.WAITING_FOR_INFERENCE ||
           status === FileProcessStatus.IN_INFERENCE ||
           status === FileProcessStatus.GENERATING_REPORT;
  }

  isDone(status: FileStatus): boolean {
    return status === FileProcessStatus.SUCCESS || status in FileErrorStatus;
  }

  printFileStatus(status: FileStatus): string {
    switch (status) {
      case FileProcessStatus.IN_PREPROCESSING:
        return this.translateService.instant('fileProcessStatus.inPreprocessing');
      case FileProcessStatus.WAITING_FOR_PREPROCESSING:
        return this.translateService.instant('fileProcessStatus.waitingForPreprocessing');
      case FileProcessStatus.IN_INFERENCE:
        return this.translateService.instant('fileProcessStatus.inInference');
      case FileProcessStatus.WAITING_FOR_INFERENCE:
        return this.translateService.instant('fileProcessStatus.waitingForInference');
      case FileProcessStatus.GENERATING_REPORT:
        return this.translateService.instant('fileProcessStatus.generatingReport');
      case FileProcessStatus.SUCCESS:
        return this.translateService.instant('fileProcessStatus.success');
      case FileErrorStatus.LANGUAGE_NOT_SUPPORTED:
        return this.translateService.instant('fileErrorStatus.unsupportedLanguage');
      case FileErrorStatus.WRONG_PREPROCESS_JSON_FORMAT:
        return this.translateService.instant('fileErrorStatus.wrongJsonFormat');
      case FileErrorStatus.WRONG_PREPROCESS_FILE_TYPE:
        return this.translateService.instant('fileErrorStatus.wrongPreprocessFileType');
      case FileErrorStatus.UNKNOWN:
        return this.translateService.instant('fileErrorStatus.unknown');
      default:
        return '';
    }
  }

  convertDateToString(date: Date, forceFrench: boolean = false): string {
    const month = date.getMonth() + 1;
    const year = date.getFullYear();
    const day = date.getDate();
    const sep = '-';

    const zeroOverflowMonthThreshold = 10;
    const isNeedingZeroOverflow = month < zeroOverflowMonthThreshold;

    const monthToString = isNeedingZeroOverflow ? '0' + month : month;

    if (this.isFrenchLanguage() || forceFrench) return day + sep + monthToString + sep + year;
    return monthToString + sep + day + sep + year;
  }

  getTaskStatusId(fileStatus: FileStatus): string {
    if (fileStatus in FileErrorStatus) {
      return '';
    }

    switch (fileStatus) {
      case FileProcessStatus.WAITING_FOR_PREPROCESSING:
        return '1';
      case FileProcessStatus.IN_PREPROCESSING:
        return '2';
      case FileProcessStatus.WAITING_FOR_INFERENCE:
        return '3';
      case FileProcessStatus.IN_INFERENCE:
        return '4';
      case FileProcessStatus.GENERATING_REPORT:
      default:
        return '5';
    }
  }

  ngOnInit(): void {}

  isFrenchLanguage(): boolean {
    return this.translateService.currentLang === 'fr'; 
  }

  logout(): void {
    this.authService.isAuthenticated$
      .pipe(take(2))  // get current val and next
      .subscribe((isAuthenticated: boolean) => {
        if (!isAuthenticated) {
          this.router.navigate(__Routes.LOGIN);
        }
      });
    this.authService.logout();
  }

  toggleViewModelChange(): void {
    this.isGridView = !this.isGridView;
  }

  displaySearch(file: FileData): string {
    if (!file.id) return '';
    return 'Fichier #' + file.id.toString();
  }

  uploadFile(event: Event) {
    const element = event.currentTarget as HTMLInputElement;
    const fileList: FileList | null = element.files;

    if (!fileList || !fileList.length) {
      return; // Cancel
    }

    const file = fileList[0];
    this.storageService.uploadFile(file).subscribe({
      next: () => {
        this.snackbarService.success(this.translateService.instant("file.uploadSucceeded"), 'Ok', 2500);
        this.refreshData();
      },
      error: (e) => {
        console.log(e);
        this.snackbarService.error(`${this.translateService.instant("file.uploadFailed")}: ${e.error}`, 'Ok', 2500);
      },
    })
  }

  isDownloadMenuAvailable(file: FileData): boolean {
    return this.authService.role === Role.BrainInnov || this.isFinalReportDownloadAvailable(file);
  }

  isCommentAvailable(file: FileData): boolean {
    return this.isFinalReportDownloadAvailable(file) || this.isErrorInFile(file);
  }

  private isErrorInFile(file: FileData): boolean {
    return file.status in FileErrorStatus;
  }

  private isFinalReportDownloadAvailable(file: FileData): boolean {
    return file.status === FileProcessStatus.SUCCESS;
  }

  getUserDownloadOptions(file: FileData): string[] {
    switch (this.authService.role) {
      case Role.BrainInnov:
        if (this.isFinalReportDownloadAvailable(file)) return [this.printDownloadOption(FileDownloads.FINAL_REPORT), this.printDownloadOption(FileDownloads.PREPROCESSED)];
        return [this.printDownloadOption(FileDownloads.PREPROCESSED)];
      case Role.Health:
      default:
        if (this.isFinalReportDownloadAvailable(file)) return [this.printDownloadOption(FileDownloads.FINAL_REPORT)];
        return [];
    }
  }

  download(option: string, file: FileData) {
    const downloadOption = this.convertStringOptionToFileDownload(option);
    switch (downloadOption) {
      case FileDownloads.FINAL_REPORT:
        return this.downloadReport(file);
      case FileDownloads.PREPROCESSED:
          return this.downloadProcessed(file);
      default:
        return;
    }
  }

  private downloadProcessed(file: FileData) {
    const { name: filename } = file;
    const name = filename.split('.')[0];
    this.storageService.downloadPreprocessed(filename)
      .subscribe((fileBlob) => {
        this.downloadFile(fileBlob, `preprocess_${name}.json`)
      });
  }

  private downloadReport(file: FileData) {
    const { id } = file;
    this.storageService.downloadReport(id)
      .subscribe((fileBlob) => {
        this.downloadFile(fileBlob, `report_${id}.pdf`);
      });
  }

  private downloadFile(blob: Blob, fileName: string) {
    const url = window.URL.createObjectURL(blob);
        
    const { nativeElement } = this.downloadAnchor;
    nativeElement.href = url;
    nativeElement.download = fileName;
    nativeElement.click();
  }

  printDownloadOption(option: FileDownloads): string {
    switch (option) {
      case FileDownloads.FINAL_REPORT:
        return this.translateService.instant('download.finalReport');
      case FileDownloads.PREPROCESSED:
      default:
        return this.translateService.instant('download.pretrainingData');
    }
  }

  openCommentDialog(file: FileData) {
    const dialogRef = this.dialog.open(CommentDialogComponent, {
      width: '700px',
      data: { filename: file.name, id: file.id},
      disableClose: true,
    });

    dialogRef.afterClosed().subscribe(result => {
      if (!result) return;
      const comments = result.comments.split('\n').map((comment: string) => {
        // remove numbering from comment
        const regex = /^[0-9]+[.]/;
        return comment.replace(regex, '').trim();
      });
      if (result.doctorPrediction) {
        comments.push(`Doctor Prediction: ${result.doctorPrediction}`);
      }
      this.reportService.addCommentsToReport(file.id, comments).subscribe({
        next: () => {
          this.snackbarService.success(this.translateService.instant('comments.success'), 'Ok', 2500);
          this.refreshData();
        },
        error: (e) => {
          this.snackbarService.error(this.translateService.instant('comments.error'), 'Ok', 2500);
        },
      });
    });
  }

  deleteFile(file: FileData) {
    this.dialog.open(ConfirmationDialogComponent, {
      disableClose: true,
      data: { filename: file.name },
    }).afterClosed().subscribe((result) => {
      if (result) {
        this.storageService.deleteFile(file.id).subscribe({
          next: () => {
            this.snackbarService.success(this.translateService.instant('file.deleteSucceeded'), 'Ok', 2500);
            this.refreshData();
          },
          error: (e) => {
            this.snackbarService.error(this.translateService.instant('file.deleteFailed'), 'Ok', 2500);
          },
        });
      }
    });
  }

  refreshData(): void {
    this.storageService.getFilesMetadata().subscribe({
      next: (data) => { 
        this.FILES = data.map(
            metadata => this.storageService.convertMetadataToFile(metadata)
          )

        this.search.setValue(''); // To trigger list refresh on first load
      },
      error: (e) => { console.error(e);},
    });
  }

  private convertStringOptionToFileDownload(option: string): FileDownloads {
    if (option === this.translateService.instant('download.finalReport')) {
      return FileDownloads.FINAL_REPORT;
    }
    return FileDownloads.PREPROCESSED;
  }

  private filter(search: string): FileData[] {
    return this.FILES.filter(file => this.isSearchIncludingFile(file, search.toLowerCase()));
  }

  private isSearchIncludingFile(file: FileData, filter: string): boolean {
    const id = file.id.toString();
    const author = file.author.toLowerCase();
    const name = file.name.toLowerCase();
    const size = file.size.toString();
    const date = file.uploadedDate;
    const fileStatus = this.printFileStatus(file.status).toLowerCase();

    if (!id || !author || !name || !size || !date || !fileStatus) return false;

    for (const _filter of filter.split(' '))
      if (id.includes(_filter) || author.includes(_filter) || name.includes(_filter) || size.includes(_filter) || date.includes(_filter) || fileStatus.includes(_filter))
        return true;

    return false;
  }
}

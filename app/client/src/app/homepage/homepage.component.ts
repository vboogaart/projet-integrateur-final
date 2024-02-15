import { HttpErrorResponse } from '@angular/common/http';
import { Component, OnInit } from '@angular/core';
import { AuthService } from '@app/services/authentication/auth.service';
import { PreprocessService } from '@app/services/preprocess/preprocess.service';
import { ReportService } from '@app/services/report/report.service';
import { StorageService } from '@app/services/storage/storage.service';

@Component({
  selector: 'app-homepage',
  templateUrl: './homepage.component.html',
  styleUrls: ['./homepage.component.scss']
})
export class HomepageComponent implements OnInit {

  constructor(private authService: AuthService, private storageService: StorageService, private preprocessService: PreprocessService, private reportService: ReportService) { 
    console.log("homepage component")
  }

  ngOnInit(): void {
    // Examples for login
    const username = "brainInnov"; // health
    const password = 'test';
    this.authService.login({username, password})
  }

  public test() {
    const data_id = 1;

    // Examples for storage service
    this.storageService.getFiles();

    // Examples for preprocess service
    this.preprocessService.getRawData(data_id).subscribe({
      next: (data: unknown) => { console.log(data);},
      error: (e: unknown) => { console.error(e);},
    });

    // const rawData = {data: "test", date: new Date()};
    // this.preprocessService.sendData(rawData).subscribe({
    //   next: (response: string) => { console.log(response);},
    //   error: (e: HttpErrorResponse) => { console.error(e);},
    // });

    this.reportService.getReports().subscribe(
      (data: Blob) => {
        const blob = new Blob([data], { type: 'application/zip' });
        const url = window.URL.createObjectURL(blob);
        window.open(url);
      },
      (error) => {
        console.error(error);
      }
    );

    // Examples for report service
    // this.reportService.getReport('a864a978-9751-47b3-82d9-81f1ae02e7e7').subscribe(
    //   (data: Blob) => {
    //     const blob = new Blob([data], { type: 'application/pdf' });
    //     const url = window.URL.createObjectURL(blob);
    //     window.open(url);
    //   },
    //   (error) => {
    //     console.error(error);
    //   }
    // );

    this.reportService.addCommentToReport(data_id, "This is a comment!").subscribe({
      next: (data: unknown) => { console.log(data);},
      error: (e: unknown) => { console.error(e);},
    });
  }
}

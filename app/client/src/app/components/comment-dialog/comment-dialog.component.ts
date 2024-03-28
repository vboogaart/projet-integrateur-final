import { Component, OnInit, Inject } from '@angular/core';
import { MAT_DIALOG_DATA, MatDialogRef } from '@angular/material/dialog';
import { Prediction } from '@app/classes/predictions';
import { ReportService } from '@app/services/report/report.service';
import { TranslateService } from '@ngx-translate/core';

export interface DialogData {
  filename: string;
  id: string;
}

@Component({
  selector: 'app-comment-dialog',
  templateUrl: './comment-dialog.component.html',
  styleUrls: ['./comment-dialog.component.scss']
})
export class CommentDialogComponent implements OnInit {
  commentsText: string = '';
  commentsPlaceholder: string = "";
  predictionLabels: string[] = [];
  selectedLabel: string = this.predictionLabels[0];
  predictions: Prediction[] = [{label: '', score: 0}];
  doctorPrediction: string = '';

  constructor(
    public reportService: ReportService,
    private translateService: TranslateService,
    public dialogRef: MatDialogRef<CommentDialogComponent>,
    @Inject(MAT_DIALOG_DATA) public data: DialogData
  ) { }

  ngOnInit(): void {
    this.getPredictions();
    this.commentsPlaceholder = this.translateService.instant('comments.placeholder');
    this.predictionLabels = [this.translateService.instant('lungCancer'), this.translateService.instant('other')];
  }

  addComments() {
    this.dialogRef.close(({comments: this.commentsText, doctorPrediction: this.doctorPrediction}));
  }

  getPredictions(): void {
    this.reportService.getReportPredictions(this.data.id).subscribe((result) => {
      this.predictions = result['predictions'];
    });
  }

}

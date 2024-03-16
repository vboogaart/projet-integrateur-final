import { Component, OnInit, Inject } from '@angular/core';
import { MAT_DIALOG_DATA, MatDialogRef } from '@angular/material/dialog';

export interface DialogData {
  filename: string;
}

@Component({
  selector: 'app-comment-dialog',
  templateUrl: './comment-dialog.component.html',
  styleUrls: ['./comment-dialog.component.scss']
})
export class CommentDialogComponent implements OnInit {
  commentsText: string = '';
  commentsPlaceholder: string = "1. Comment 1\n2. Comment 2\n ....";
  predictionLabels: string[] = ['Cancer du poumon', 'Other'];
  selectedLabel: string = this.predictionLabels[0];

  constructor(
    public dialogRef: MatDialogRef<CommentDialogComponent>,
    @Inject(MAT_DIALOG_DATA) public data: DialogData
  ) { }

  ngOnInit(): void {
  }

  addComments() {
    // this.dialogRef.close(this.commentsText);
  }

}

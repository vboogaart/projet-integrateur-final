import { Injectable } from '@angular/core';
import { MatSnackBar, MatSnackBarHorizontalPosition } from '@angular/material/snack-bar';

enum SnackBarStyle {
  INFO = 'snackbar-info',
  ERROR = 'snackbar-error',
  SUCCESS = 'snackbar-success',
}
@Injectable({
  providedIn: 'root',
})
export class SnackbarService {
  private readonly horizontalPos = 'right';
  private readonly verticalPos = 'bottom';
  
  constructor(private snackbar: MatSnackBar) { }


  info(message: string, action?: string, duration?: number) {
    this.open(message, SnackBarStyle.INFO, action, duration, );
  }

  error(message: string, action?: string, duration?: number) {
    this.open(message, SnackBarStyle.ERROR, action, duration);
  }

  success(message: string, action?: string, duration?: number) {
    this.open(message, SnackBarStyle.SUCCESS, action, duration);
  }

  private open(message: string, style: SnackBarStyle, action?: string, duration?: number) {
    this.snackbar.open(message, action, {
      duration,
      horizontalPosition: this.horizontalPos,
      verticalPosition: this.verticalPos,
      panelClass: [style],
    })
  }
}

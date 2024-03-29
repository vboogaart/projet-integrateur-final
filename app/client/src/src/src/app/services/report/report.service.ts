import { HttpClient, HttpHeaders } from '@angular/common/http';
import { Injectable } from '@angular/core';
import { ReportPrediction } from '@app/classes/predictions';
import { Observable } from 'rxjs';
import { environment } from 'src/environments/environment';

const REPORT_URL = `${environment.proxyUrl}/reports`;

@Injectable({
  providedIn: 'root'
})

export class ReportService {
  
  constructor(private http : HttpClient) { }

  /**
   * Retrieves a report.
   * @param id - The ID of the report to retrieve.
   * @returns An observable that emits the retrieved report.
   */
  public getReport(id: string): Observable<Blob> {
    const headers = new HttpHeaders();
    const request = this.http.get(`${REPORT_URL}/${id}`, {headers, responseType: 'blob'});
    return request;
  }

  /**
   * Retrieves all reports.
   * @returns An observable that emits the retrieved reports.
   */
  public getReports(): Observable<Blob> {
    const headers = new HttpHeaders();
    headers.set('Accept', 'application/pdf');
    return this.http.get(`${REPORT_URL}`, {headers, responseType: 'blob'});
  }


  /**
   * Adds a comment to a report.
   * @param id - The ID of the report to add a comment to.
   * @param comment - The comment to add.
   * @returns The response from the server.
   */
  public addCommentsToReport(id: string, comments: string[]): Observable<string> {
    const request = this.http.post(`${REPORT_URL}/${id}/comments`, comments, { responseType: 'text' });
    return request;
  }

  public getReportPredictions(id: string): Observable<ReportPrediction> {
    return this.http.get(`${REPORT_URL}/info/${id}`) as Observable<ReportPrediction>;
  }

}

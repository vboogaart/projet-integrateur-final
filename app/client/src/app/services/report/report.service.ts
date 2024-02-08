import { HttpClient, HttpHeaders } from '@angular/common/http';
import { Injectable } from '@angular/core';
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
  public getReport(id: number): Observable<unknown> {
    const request = this.http.get(`${REPORT_URL}/${id}`);
    return request;
  }

  /**
   * Retrieves all reports.
   * @returns An observable that emits the retrieved reports.
   */
  public getReports(): Observable<unknown> {
    const request = this.http.get(`${REPORT_URL}/`);
    return request;
  }


  /**
   * Adds a comment to a report.
   * @param id - The ID of the report to add a comment to.
   * @param comment - The comment to add.
   * @returns The response from the server.
   */
  public addCommentToReport(id: number, comment: string): Observable<unknown> {
    const request = this.http.post(`${REPORT_URL}/id=${id}/comment`, { params: { comment }});
    return request;
  }
}

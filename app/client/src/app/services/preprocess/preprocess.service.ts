import { Injectable } from '@angular/core';
import { HttpClient, HttpErrorResponse, HttpHeaders } from '@angular/common/http';
import { environment } from 'src/environments/environment';
import { Observable, map } from 'rxjs';

const PREPROCESS_URL = `${environment.proxyUrl}/preprocess`;
interface RawData {
  data: unknown; // TODO: TBD type of data
  date: Date;
}

@Injectable({
  providedIn: 'root'
})
export class PreprocessService {

  constructor(private http: HttpClient) { }

  /**
   * Retrieves raw data from the server.
   * @param id - The ID of the raw data to retrieve.
   * @returns The retrieved raw data.
   */
  public getRawData(id: number): Observable<RawData> {
    const request = this.http.get<RawData>(`${PREPROCESS_URL}`, { params: { id }});
    return request;
  }
  
  /**
   * Sends data (preprocessed or not) to the server for preprocessing.
   * @param data - The data to be sent.
   * @returns The response from the server.
   */
  public sendData(data: RawData): Observable<unknown> {
    const request = this.http.post(`${PREPROCESS_URL}`, data);
    return request;
  }
}
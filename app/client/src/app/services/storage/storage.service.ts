import { HttpClient, HttpHandler, HttpHeaders } from '@angular/common/http';
import { Injectable } from '@angular/core';
import { Observable } from 'rxjs';
import { environment } from 'src/environments/environment';

const STORAGE_URL = `${environment.proxyUrl}`;
const PREPROCESS_URL = `${environment.proxyUrl}/preprocess`;
interface PreprocessedData {
  text: string;
  id: string;
}
@Injectable({
  providedIn: 'root'
})
export class StorageService {

  constructor(private http: HttpClient) { }
  
  /**
   * Retrieves files for a given user.
   * @param user_id - The ID of the user.
   * @returns An observable that emits the retrieved files.
   */
  public getFiles(): Observable<unknown> {
    const request = this.http.get(`${STORAGE_URL}/files`);
    return request;
  }

   /**
   * Retrieves raw data from the server.
   * @param id - The ID of the raw data to retrieve.
   * @returns The retrieved raw data.
   */
   public getPreprocessedData(filename: string): Observable<PreprocessedData> {
    const request = this.http.get<PreprocessedData>(`${PREPROCESS_URL}/${filename}`);
    return request;
  }

  public uploadFile(file: File): Observable<string> {
    const formData = new FormData();
    formData.append('data', file);

    return this.http.post(`${STORAGE_URL}/preprocess`, formData, { responseType: 'text' });
  }
}

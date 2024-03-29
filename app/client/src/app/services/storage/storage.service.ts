import { formatDate } from '@angular/common';
import { HttpClient, HttpHandler, HttpHeaders } from '@angular/common/http';
import { Injectable } from '@angular/core';
import { FileMetadata, FileData } from '@app/classes/file';
import { FileStatus } from '@app/classes/file-status';
import { Observable, map } from 'rxjs';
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
   * Retrieves file's metadata.
   * @returns An observable that emits the retrieved files.
   */
  public getFilesMetadata(): Observable<FileMetadata[]> {
    const request = this.http.get<FileMetadata[]>(`${STORAGE_URL}/files`);
    return request;
  }

  /**
   * Retrieves one file metadata.
   * @returns An observable that emits the retrieved files.
   */
  public getFileMetadata(): Observable<FileMetadata[]> {
    const request = this.http.get<FileMetadata[]>(`${STORAGE_URL}/files`);
    return request;
  }
    
  public convertMetadataToFile(metadata: FileMetadata): FileData {
    return {
      id: metadata.id,
      author: metadata.author,
      name: metadata.filename,
      uploadedDate: formatDate(metadata.date_upload, 'shortDate', 'en-US'),
      size: metadata.file_size,
      status: metadata.status as FileStatus,
      completion: metadata.completion
    }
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
    
    // const headers = new HttpHeaders().set('Content-Length', file.size.toString());
    return this.http.post(`${STORAGE_URL}/preprocess`, formData, { responseType: 'text' });
  }

  public deleteFile(fileId: string): Observable<void> {
    return this.http.delete<void>(`${STORAGE_URL}/files/${fileId}`);
  }

  public downloadReport(reportId: string): Observable<Blob> {
    return this.downloadFileBlob(`${STORAGE_URL}/reports/${reportId}`);
  }

  public downloadPreprocessed(filename: string) {
    return this.downloadFileBlob(`${STORAGE_URL}/preprocess/${filename}`);
  }

  private downloadFileBlob(url: string) {
    return this.http.get(
      url,
      { responseType: 'arraybuffer', observe: 'response' }
    ).pipe(map((res) => {
      const { body: data } = res;
      const type = res.headers.get('Content-Type');
      if (!data || !type) {
        throw Error('Received null body or content type in report download response');
      }
      return new Blob([data], { type });
    }));
  }
}

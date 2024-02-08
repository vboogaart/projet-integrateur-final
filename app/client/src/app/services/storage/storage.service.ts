import { HttpClient, HttpHandler, HttpHeaders } from '@angular/common/http';
import { Injectable } from '@angular/core';
import { Observable } from 'rxjs';
import { environment } from 'src/environments/environment';

const STORAGE_URL = `${environment.proxyUrl}`;

@Injectable({
  providedIn: 'root'
})

export class StorageService {

  constructor(private http:HttpClient) { }
  
  /**
   * Retrieves files for a given user.
   * @param user_id - The ID of the user.
   * @returns An observable that emits the retrieved files.
   */
  public getFiles(): Observable<unknown> {
    const request = this.http.get(`${STORAGE_URL}/files`);
    return request;
  }
}

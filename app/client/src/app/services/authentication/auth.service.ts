import { HttpClient } from '@angular/common/http';
import { Injectable } from '@angular/core';
import { BehaviorSubject, Observable, of } from 'rxjs';
import { catchError, map, tap } from 'rxjs/operators';
import { environment } from 'src/environments/environment';
import { Credentials } from '@app/classes/credentials';

export enum Role {
    Health = 1,
    BrainInnov = 2,
}
@Injectable({
    providedIn: 'root',
})
export class AuthService {
    private isAuthSubject = new BehaviorSubject(false);
    get isAuthenticated$(): Observable<boolean> {
        return this.isAuthSubject;
    }

    get isAuthenticated() {
        return this.isAuthSubject.value;
    }

    public role: Role | undefined = undefined;

    constructor(private http: HttpClient) {
        this.checkCredentials();
    }

    private checkCredentials() {
        const token = localStorage.getItem('token');
        const roleStr = localStorage.getItem('role');

        if (!roleStr || !token) {
            this.logout();
            return;
        }

        if (this.isTokenExpired(token)) {
            this.logout();
            return;
        }

        this.role = Number.parseInt(roleStr);
        this.setIsAuth(true);
    }

    private isTokenExpired(token: string) {
        const expiry = (JSON.parse(atob(token.split('.')[1]))).exp;
        return (Math.floor((new Date).getTime() / 1000)) >= expiry;
    }

    /**
     * Logs in the user.
     * @param credentials - The user credentials.
     * @returns The response from the server.
     */
    public login(credentials: Credentials) {
      this.role = Role.BrainInnov;
      this.setIsAuth(true);
        // console.log('creds:', credentials);
        // const res = this.http.post(`${environment.proxyUrl}/login`, credentials);
        // res.subscribe({
        //     next: (response) => {
        //         const { token, role } = response as { token: string, role: number };

        //         localStorage.setItem('token', token);
        //         localStorage.setItem('role', role.toString());

        //         this.role = role;
        //         this.setIsAuth(true);
        //     },
        //     error: () => {
        //         this.setIsAuth(false);
        //     },
        // });
    }

    /**
     * Logs out the user.
    */
    public logout() {
        localStorage.removeItem('token');
        localStorage.removeItem('role');
        this.setIsAuth(false);
        this.role = undefined;
    }

    /**
     * Set the user authentication status.
     * @param value - The authentication status.
     */
    private setIsAuth(value: boolean) {
        this.isAuthSubject.next(value);
    }
}

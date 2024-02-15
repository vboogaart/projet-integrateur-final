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
    public role: Role | undefined = Role.BrainInnov;

    constructor(private http: HttpClient) {}

    /**
     * Logs in the user.
     * @param credentials - The user credentials.
     * @returns The response from the server.
     */
    public login(credentials: Credentials) {
        console.log('creds:', credentials);
        const res = this.http.post(`${environment.proxyUrl}/login`, credentials);
        res.subscribe({
            next: (response) => {
                const { token, role } = response as { token: string, role: number };
                localStorage.setItem('token', token);
                this.role = role;
                this.setIsAuth(true);
            },
            error: () => {
                this.setIsAuth(false);
            },
        });
    }

    /**
     * Logs out the user.
    */
    public logout() {
        localStorage.removeItem('token');
        this.setIsAuth(false);
    }

    /**
     * Set the user authentication status.
     * @param value - The authentication status.
     */
    private setIsAuth(value: boolean) {
        if (this.isAuthSubject.value === value) {
            return;
        }
        this.isAuthSubject.next(value);
    }
}

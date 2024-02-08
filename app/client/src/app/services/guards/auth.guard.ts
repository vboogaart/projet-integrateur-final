import { Injectable } from '@angular/core';
import { CanActivate, Router } from '@angular/router';
import { Observable } from 'rxjs';
import { first } from 'rxjs/operators';
import { AuthService } from '@app/services/authentication/auth.service';

@Injectable({
    providedIn: 'root',
})
export class AuthGuard implements CanActivate {
    constructor(private authService: AuthService, private router: Router) {}

    /**
     * Checks if the user is authenticated.
     * @returns True if the user is authenticated, false otherwise.
     */
    public canActivate(): Observable<boolean> {
        const isAuthenticated$ = this.authService.isAuthenticated$;
        isAuthenticated$.pipe(first()).subscribe((isAuth) => {
            if (!isAuth) {
                this.router.navigate(['/login']);
            }
        });
        return isAuthenticated$;
    }
}

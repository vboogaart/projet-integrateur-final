import { Injectable } from '@angular/core';
import { CanActivate, Router } from '@angular/router';
import { Observable } from 'rxjs';
import { first } from 'rxjs/operators';
import { AuthService } from '@app/services/authentication/auth.service';
import { __Routes } from '@app/classes/routes';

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
        isAuthenticated$.subscribe((isAuth) => {
            if (!isAuth) {
                this.router.navigate([__Routes.LOGIN]);
            }
        });
        return isAuthenticated$;
    }
}

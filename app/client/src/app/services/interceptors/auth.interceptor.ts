import { HttpEvent, HttpHandler, HttpHeaders, HttpInterceptor, HttpRequest } from '@angular/common/http';
import { Injectable } from '@angular/core';
import { AuthService } from '@app/services/authentication/auth.service';
import { Observable, catchError, throwError } from 'rxjs';

@Injectable()
export class AuthInterceptor implements HttpInterceptor {
    constructor(private authService: AuthService) {}

    /**
     * Intercepts the HTTP request and adds the token to the request headers.
     * @param request - The HTTP request.
     * @param next - The HTTP handler.
     * @returns The HTTP event.
     */
    public intercept(request: HttpRequest<unknown>, next: HttpHandler): Observable<HttpEvent<unknown>> {
        const token = localStorage.getItem('token');
        request = request.clone({
            setHeaders: { 'Authorization': `Bearer ${token}` }
        });

        return next.handle(request).pipe(
            catchError((err) => {
                if ([401, 403].includes(err.status)) {
                    this.authService.logout();
                }

                const error = err.error?.message || err.statusText;
                return throwError(() => error);
            })
        );
    }
}

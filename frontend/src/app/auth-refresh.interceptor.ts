import { HttpBackend, HttpClient, HttpErrorResponse, HttpInterceptorFn, HttpRequest } from '@angular/common/http';
import { inject, Injector } from '@angular/core';
import { Observable, catchError, finalize, shareReplay, switchMap, throwError } from 'rxjs';
import { environment } from '../environments/environment';
import { Auth } from '../services/auth';

// Endpoints that must never trigger a refresh-and-retry (they decide login state themselves).
const SKIP = ['/accounts/login/', '/accounts/register/', '/accounts/refresh/', '/accounts/logout/',
  '/accounts/session/', '/accounts/csrf/', '/accounts/password-reset'];

let refreshInFlight: Observable<unknown> | null = null;

/**
 * The access cookie lasts 1 hour. When an API call comes back 401, renew it once with the
 * 7-day refresh cookie and retry the request, so the user isn't silently logged out mid-visit.
 */
export const authRefreshInterceptor: HttpInterceptorFn = (req, next) => {
  if (!req.url.startsWith(environment.apiUrl) || SKIP.some(path => req.url.includes(path))) {
    return next(req);
  }

  // Plain HttpClient on the raw backend so the refresh call doesn't loop through interceptors.
  const rawHttp = new HttpClient(inject(HttpBackend));
  const injector = inject(Injector);

  return next(req).pipe(
    catchError((error: unknown) => {
      if (!(error instanceof HttpErrorResponse) || error.status !== 401) {
        return throwError(() => error);
      }

      refreshInFlight ??= rawHttp.post(`${environment.apiUrl}/accounts/refresh/`, {}, { withCredentials: true }).pipe(
        finalize(() => { refreshInFlight = null; }),
        shareReplay(1),
      );

      return refreshInFlight.pipe(
        switchMap(() => next(req.clone({ withCredentials: true }) as HttpRequest<unknown>)),
        catchError(refreshError => {
          // Refresh token expired/revoked: the session is really over.
          if (refreshError instanceof HttpErrorResponse && refreshError.status === 401) {
            injector.get(Auth).handleSessionExpired();
          }
          return throwError(() => error);
        }),
      );
    }),
  );
};

import { ApplicationConfig, provideBrowserGlobalErrorListeners, provideZoneChangeDetection, inject, provideAppInitializer } from '@angular/core';
import { provideRouter, withInMemoryScrolling } from '@angular/router';
import { provideHttpClient, withFetch, withInterceptors } from '@angular/common/http';
import { routes } from './app.routes';
import { csrfInterceptor } from './csrf.interceptor';
import { authRefreshInterceptor } from './auth-refresh.interceptor';
import { Auth } from '../services/auth';

export const appConfig: ApplicationConfig = {
  providers: [
    provideBrowserGlobalErrorListeners(),
    provideZoneChangeDetection({ eventCoalescing: true }),
    provideRouter(routes, withInMemoryScrolling({ scrollPositionRestoration: 'top', anchorScrolling: 'enabled' })),
    // Not returned on purpose: rendering must not wait for the backend. Guards await initialize().
    provideAppInitializer(() => { inject(Auth).initialize(); }),
    provideHttpClient(
      withFetch(),
      withInterceptors([csrfInterceptor, authRefreshInterceptor])
    ),
  ]
};

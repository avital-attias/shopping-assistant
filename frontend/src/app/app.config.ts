import { ApplicationConfig, provideBrowserGlobalErrorListeners } from '@angular/core';
import { provideHttpClient, withFetch } from '@angular/common/http';
import { provideRouter } from '@angular/router';

import { routes } from './app.routes';

/**
 * App-wide services — the Angular equivalent of builder.Services in Program.cs.
 */
export const appConfig: ApplicationConfig = {
  providers: [
    provideBrowserGlobalErrorListeners(),
    provideRouter(routes),
    // HttpClient for calling the .NET API (withFetch = use the browser's modern fetch API)
    provideHttpClient(withFetch()),
  ],
};

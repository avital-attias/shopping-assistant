import { ApplicationConfig, provideBrowserGlobalErrorListeners } from '@angular/core';
import { MAT_ICON_DEFAULT_OPTIONS } from '@angular/material/icon';
import { provideHttpClient, withFetch } from '@angular/common/http';
import { provideRouter, withComponentInputBinding } from '@angular/router';

import { routes } from './app.routes';

/**
 * App-wide services — the Angular equivalent of builder.Services in Program.cs.
 */
export const appConfig: ApplicationConfig = {
  providers: [
    provideBrowserGlobalErrorListeners(),
    // withComponentInputBinding: URL parameters (like :code) are passed to the page's input()
    provideRouter(routes, withComponentInputBinding()),
    // HttpClient for calling the .NET API (withFetch = use the browser's modern fetch API)
    provideHttpClient(withFetch()),
    // <mat-icon> uses the Material Symbols font (its CSS is in angular.json "styles")
    { provide: MAT_ICON_DEFAULT_OPTIONS, useValue: { fontSet: 'material-symbols-outlined' } },
  ],
};

import { Routes } from '@angular/router';

/**
 * The site's pages: which component is shown for which URL.
 * Empty for now — the category and sale pages are added in step 4.
 */
export const routes: Routes = [
  // Temporary: any unknown URL (e.g. /category/shoes before it exists) goes back to the home page
  { path: '**', redirectTo: '' },
];

import { Routes } from '@angular/router';

import { ProductListPage } from './products/product-list-page/product-list-page';

/**
 * The site's pages: which component is shown for which URL.
 * Like [Route] attributes in .NET — ":code" is a parameter, like {id}.
 */
export const routes: Routes = [
  // The home page shows the shoes category
  { path: '', redirectTo: 'category/shoes', pathMatch: 'full' },

  // /category/shoes, /category/kids, /category/babies — "code" reaches ProductListPage as an input
  { path: 'category/:code', component: ProductListPage },

  // /sale — the same page component; "data" also reaches it as an input (onSale = true)
  { path: 'sale', component: ProductListPage, data: { onSale: true } },

  // Any unknown URL goes back to the home page
  { path: '**', redirectTo: '' },
];

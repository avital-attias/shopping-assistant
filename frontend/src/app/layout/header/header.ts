import { Component, computed, inject } from '@angular/core';
import { toSignal } from '@angular/core/rxjs-interop';
import { MatBadgeModule } from '@angular/material/badge';
import { MatButtonModule } from '@angular/material/button';
import { MatIconModule } from '@angular/material/icon';
import { RouterLink, RouterLinkActive } from '@angular/router';
import { catchError, of } from 'rxjs';

import { CatalogApi } from '../../services/catalog-api';

/** One link in the top navigation bar. */
interface NavItem {
  label: string;
  link: string;
}

/**
 * The site header: logo + navigation menu + a cart icon (for the look only — there is no cart yet).
 * The categories in the menu come from the API (GET /api/categories).
 */
@Component({
  selector: 'app-header',
  // Every directive the template uses must be imported here:
  // routerLink / routerLinkActive, and Angular Material's icon, round button and badge
  imports: [RouterLink, RouterLinkActive, MatIconModule, MatButtonModule, MatBadgeModule],
  templateUrl: './header.html',
  styleUrl: './header.scss',
})
export class Header {
  private readonly api = inject(CatalogApi);

  /**
   * The categories as a Signal: starts as [] and fills in when the API answers.
   * toSignal subscribes to the Observable — this is the moment the HTTP request is sent.
   * catchError: if the API is down, log it and show an empty menu instead of crashing.
   */
  private readonly categories = toSignal(
    this.api.getCategories().pipe(
      catchError((err) => {
        console.error('Could not load categories', err);
        return of([]);
      }),
    ),
    { initialValue: [] },
  );

  /**
   * computed = a Signal derived from other Signals.
   * It recalculates automatically whenever categories() changes.
   */
  protected readonly navItems = computed<NavItem[]>(() => [
    ...this.categories().map((c) => ({ label: c.name, link: `/category/${c.code}` })),
    { label: 'מבצעים', link: '/sale' }, // not a category in the database — a fixed link
  ]);
}

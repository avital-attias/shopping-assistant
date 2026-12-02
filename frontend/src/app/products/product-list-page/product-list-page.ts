import { Component, computed, inject, input, linkedSignal } from '@angular/core';
import { rxResource } from '@angular/core/rxjs-interop';

import { CatalogApi } from '../../services/catalog-api';
import { ProductCard } from '../product-card/product-card';

/**
 * A page that lists products in a grid: /category/shoes, /category/kids …
 * A "smart" component: it loads the data, then passes it to ProductCard for display.
 */
@Component({
  selector: 'app-product-list-page',
  imports: [ProductCard],
  templateUrl: './product-list-page.html',
  styleUrl: './product-list-page.scss',
})
export class ProductListPage {
  private readonly api = inject(CatalogApi);

  /**
   * The ":code" part of the URL (/category/:code).
   * Filled automatically by the router, thanks to withComponentInputBinding() in app.config.ts.
   */
  readonly code = input.required<string>();

  /**
   * rxResource = an async request whose state the template can read:
   *   isLoading() / error() / hasValue() / value() / reload()
   * "params" is reactive: whenever code() changes (clicking another category),
   * the old request is cancelled and the products are loaded again.
   */
  protected readonly products = rxResource({
    params: () => ({ category: this.code() }),
    stream: ({ params }) => this.api.getProducts(params),
  });

  /** All loaded products, or [] while loading / on error (value() would throw on error). */
  private readonly allProducts = computed(() => (this.products.hasValue() ? this.products.value() : []));

  /**
   * The selected sub-category filter (null = "הכל").
   * linkedSignal = a writable signal that RESETS whenever its source changes:
   * moving to another category clears the filter automatically.
   */
  protected readonly selectedSubCategory = linkedSignal<string, string | null>({
    source: this.code,
    computation: () => null,
  });

  /** The distinct sub-categories of the loaded products, for the filter buttons. */
  protected readonly subCategories = computed(() =>
    [...new Set(this.allProducts().map((p) => p.subCategory))].sort((a, b) => a.localeCompare(b, 'he')),
  );

  /** The products after the sub-category filter — filtered here in the browser, no new request. */
  protected readonly visibleProducts = computed(() => {
    const selected = this.selectedSubCategory();
    return selected ? this.allProducts().filter((p) => p.subCategory === selected) : this.allProducts();
  });

  /** Hebrew category name for the breadcrumb (taken from the products themselves). */
  protected readonly categoryName = computed(() => this.allProducts()[0]?.categoryName ?? '');

  protected selectSubCategory(subCategory: string | null): void {
    this.selectedSubCategory.set(subCategory);
  }
}

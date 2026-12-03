import { Component, computed, inject, input, linkedSignal } from '@angular/core';
import { rxResource } from '@angular/core/rxjs-interop';

import { ProductSummary } from '../../models/product';
import { CatalogApi } from '../../services/catalog-api';
import { ChatStore } from '../../services/chat-store';
import { ProductCard } from '../product-card/product-card';

/**
 * A page that lists products in a grid. One component, two kinds of pages:
 *   /category/shoes  → the products of one category  (code = "shoes")
 *   /sale            → products on sale, all categories (onSale = true, from the route's data)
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
  private readonly chat = inject(ChatStore);

  /** The ids the assistant recommended in its last answer (shared with the chat panel). */
  protected readonly recommendedIds = this.chat.recommendedIds;

  /**
   * The ":code" part of the URL (/category/:code). Empty on the sale page.
   * Route parameters and route data reach the inputs thanks to withComponentInputBinding().
   */
  readonly code = input<string>();

  /** true on the sale page — set by data: { onSale: true } in app.routes.ts. */
  readonly onSale = input(false);

  /**
   * rxResource = an async request whose state the template can read:
   *   isLoading() / error() / hasValue() / value() / reload()
   * "params" is reactive: whenever code() or onSale() changes,
   * the old request is cancelled and the products are loaded again.
   * Only the filters that apply are sent (undefined = not sent).
   */
  protected readonly products = rxResource({
    params: () => ({ category: this.code(), onSale: this.onSale() || undefined }),
    stream: ({ params }) => this.api.getProducts(params),
  });

  /** All loaded products, or [] while loading / on error (value() would throw on error). */
  private readonly allProducts = computed(() => (this.products.hasValue() ? this.products.value() : []));

  /**
   * Which field the filter buttons group by:
   * a category page → sub-category (נעלי ספורט, מגפיים…)
   * the sale page   → category (נעלי ילדים, בגדי ילדים, תינוקות) — sub-category names repeat across categories
   */
  private readonly groupOf = computed<(p: ProductSummary) => string>(() =>
    this.onSale() ? (p) => p.categoryName : (p) => p.subCategory,
  );

  /**
   * The selected filter button (null = "הכל").
   * linkedSignal = a writable signal that RESETS whenever its source changes:
   * moving to another page clears the filter automatically.
   */
  protected readonly selectedGroup = linkedSignal<unknown, string | null>({
    source: () => [this.code(), this.onSale()],
    computation: () => null,
  });

  /** The distinct groups of the loaded products, for the filter buttons. */
  protected readonly groups = computed(() => {
    const groupOf = this.groupOf();
    return [...new Set(this.allProducts().map(groupOf))].sort((a, b) => a.localeCompare(b, 'he'));
  });

  /**
   * The products after the filter — filtered here in the browser, no new request.
   * Recommended products come first; the rest keep the API's order.
   * ([...array] makes a copy first: sort() changes the array it is called on.
   *  JavaScript's sort is stable, so products that compare equal keep their order.)
   */
  protected readonly visibleProducts = computed(() => {
    const selected = this.selectedGroup();
    const groupOf = this.groupOf();
    const recommended = this.recommendedIds();
    const filtered = selected ? this.allProducts().filter((p) => groupOf(p) === selected) : this.allProducts();
    return [...filtered].sort((a, b) => Number(recommended.has(b.id)) - Number(recommended.has(a.id)));
  });

  /** The page title for the breadcrumb: "מבצעים", or the category's Hebrew name. */
  protected readonly title = computed(() =>
    this.onSale() ? 'מבצעים' : (this.allProducts()[0]?.categoryName ?? ''),
  );

  protected selectGroup(group: string | null): void {
    this.selectedGroup.set(group);
  }
}

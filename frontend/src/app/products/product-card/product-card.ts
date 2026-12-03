import { Component, computed, input } from '@angular/core';
import { DecimalPipe } from '@angular/common';
import { MatIconModule } from '@angular/material/icon';

import { ProductSummary } from '../../models/product';

/**
 * One product card in the grid.
 * A "presentational" component: it gets its data from outside (inputs)
 * and only displays it — it never calls the API itself.
 *
 * Usage: <app-product-card [product]="p" [recommended]="true" />
 */
@Component({
  selector: 'app-product-card',
  imports: [DecimalPipe, MatIconModule],
  templateUrl: './product-card.html',
  styleUrl: './product-card.scss',
  // Adds the CSS class "recommended" to the <app-product-card> element itself
  host: { '[class.recommended]': 'recommended()' },
})
export class ProductCard {
  /** input.required: the parent MUST pass a product, or the build fails. */
  readonly product = input.required<ProductSummary>();

  /** Marked by the shopping assistant (blue border + badge). Optional, default false. */
  readonly recommended = input(false);

  /**
   * "מידות 36 עד 41", a single size, or null when nothing is in stock.
   * "עד" rather than a dash: in right-to-left text "36–41" would be displayed as "41–36".
   */
  protected readonly sizeRange = computed(() => {
    const sizes = this.product().availableSizes;
    if (sizes.length === 0) return null;
    if (sizes.length === 1) return sizes[0] === 'אחידה' ? 'מידה אחידה' : `מידה ${sizes[0]}`;
    return `מידות ${sizes[0]} עד ${sizes[sizes.length - 1]}`;
  });
}

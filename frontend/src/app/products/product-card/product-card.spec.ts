import { ComponentFixture, TestBed } from '@angular/core/testing';

import { ProductCard } from './product-card';
import { ProductSummary } from '../../models/product';

/** A sample product; each test overrides only what it checks. */
function makeProduct(overrides: Partial<ProductSummary> = {}): ProductSummary {
  return {
    id: 1,
    name: 'נעל ריצה לייט',
    brand: 'Stride',
    categoryCode: 'shoes',
    categoryName: 'הנעלה',
    subCategory: 'נעלי ספורט',
    price: 249,
    salePrice: null,
    finalPrice: 249,
    isOnSale: false,
    imageUrl: null,
    availableSizes: ['36', '37', '38', '39', '40', '41'],
    ...overrides,
  };
}

describe('ProductCard', () => {
  let fixture: ComponentFixture<ProductCard>;

  /** Creates the card with the given inputs and returns its rendered HTML element. */
  async function render(product: ProductSummary, recommended = false): Promise<HTMLElement> {
    fixture = TestBed.createComponent(ProductCard);
    fixture.componentRef.setInput('product', product); // like [product]="..." in a template
    fixture.componentRef.setInput('recommended', recommended);
    await fixture.whenStable();
    return fixture.nativeElement as HTMLElement;
  }

  beforeEach(async () => {
    await TestBed.configureTestingModule({ imports: [ProductCard] }).compileComponents();
  });

  it('shows name, brand, price and size range', async () => {
    const el = await render(makeProduct());
    expect(el.querySelector('.name')?.textContent).toContain('נעל ריצה לייט');
    expect(el.querySelector('.brand')?.textContent).toContain('Stride');
    expect(el.querySelector('.final')?.textContent).toContain('249');
    expect(el.querySelector('.original')).toBeNull();
    expect(el.querySelector('.sizes')?.textContent).toContain('מידות 36 עד 41');
  });

  it('shows the sale price, the crossed-out original price and a sale badge', async () => {
    const el = await render(makeProduct({ price: 459, salePrice: 399, finalPrice: 399, isOnSale: true }));
    expect(el.querySelector('.final')?.textContent).toContain('399');
    expect(el.querySelector('.original')?.textContent).toContain('459');
    expect(el.querySelector('.badge.sale')).not.toBeNull();
  });

  it('shows the product image, or a placeholder when there is none', async () => {
    let el = await render(makeProduct({ imageUrl: '/images/products/1.svg' }));
    expect(el.querySelector('img')?.getAttribute('src')).toBe('/images/products/1.svg');
    expect(el.querySelector('img')?.getAttribute('alt')).toBe('נעל ריצה לייט');

    el = await render(makeProduct({ imageUrl: null }));
    expect(el.querySelector('img')).toBeNull();
    expect(el.querySelector('.placeholder')?.textContent).toContain('נעלי ספורט');
  });

  it('shows "אזל מהמלאי" when no size is in stock', async () => {
    const el = await render(makeProduct({ availableSizes: [] }));
    expect(el.querySelector('.out-of-stock')?.textContent).toContain('אזל מהמלאי');
  });

  it('shows "מידה אחידה" for one-size products', async () => {
    const el = await render(makeProduct({ availableSizes: ['אחידה'] }));
    expect(el.querySelector('.sizes')?.textContent).toContain('מידה אחידה');
  });

  it('marks a recommended product with a class and a badge', async () => {
    const el = await render(makeProduct(), true);
    expect(el.classList).toContain('recommended');
    expect(el.querySelector('.badge.recommended')?.textContent).toContain('מומלץ');
  });
});

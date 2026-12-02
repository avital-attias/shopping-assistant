import { ComponentFixture, TestBed } from '@angular/core/testing';
import { provideHttpClient } from '@angular/common/http';
import { HttpTestingController, provideHttpClientTesting } from '@angular/common/http/testing';

import { ProductListPage } from './product-list-page';
import { ProductSummary } from '../../models/product';
import { environment } from '../../../environments/environment';

/** Builds a minimal product for the tests. */
function product(id: number, subCategory: string): ProductSummary {
  return {
    id,
    name: `מוצר ${id}`,
    brand: 'Stride',
    categoryCode: 'shoes',
    categoryName: 'הנעלה',
    subCategory,
    price: 100,
    salePrice: null,
    finalPrice: 100,
    isOnSale: false,
    imageUrl: null,
    availableSizes: ['38'],
  };
}

const PRODUCTS = [product(1, 'נעלי ספורט'), product(2, 'נעלי ספורט'), product(3, 'מגפיים')];

describe('ProductListPage', () => {
  let fixture: ComponentFixture<ProductListPage>;
  let http: HttpTestingController;
  let el: HTMLElement;

  beforeEach(async () => {
    await TestBed.configureTestingModule({
      imports: [ProductListPage],
      providers: [provideHttpClient(), provideHttpClientTesting()],
    }).compileComponents();

    http = TestBed.inject(HttpTestingController);
    fixture = TestBed.createComponent(ProductListPage);
    fixture.componentRef.setInput('code', 'shoes'); // as if the URL were /category/shoes
    el = fixture.nativeElement as HTMLElement;
    fixture.detectChanges();
  });

  /** Answers the pending products request, then waits for the page to update. */
  async function respond(body: ProductSummary[] | null, status = 200): Promise<void> {
    const req = http.expectOne((r) => r.url === `${environment.apiUrl}/products`);
    expect(req.request.params.get('category')).toBe('shoes');
    if (status === 200) req.flush(body);
    else req.flush('error', { status, statusText: 'Server Error' });
    await fixture.whenStable();
  }

  it('shows a loading message until the API answers', () => {
    expect(el.querySelector('.status')?.textContent).toContain('טוען');
    http.expectOne((r) => r.url === `${environment.apiUrl}/products`).flush([]);
  });

  it('shows a card for every product, the breadcrumb and the sub-category buttons', async () => {
    await respond(PRODUCTS);
    expect(el.querySelectorAll('app-product-card').length).toBe(3);
    expect(el.querySelector('.breadcrumb')?.textContent).toContain('הנעלה');
    const buttons = Array.from(el.querySelectorAll('.filters button')).map((b) => b.textContent?.trim());
    expect(buttons).toEqual(['הכל', 'מגפיים', 'נעלי ספורט']);
  });

  it('filters by sub-category in the browser, without a new request', async () => {
    await respond(PRODUCTS);
    const sportButton = Array.from(el.querySelectorAll<HTMLButtonElement>('.filters button')).find(
      (b) => b.textContent?.trim() === 'נעלי ספורט',
    )!;
    sportButton.click();
    await fixture.whenStable();

    expect(el.querySelectorAll('app-product-card').length).toBe(2);
    expect(el.querySelector('.breadcrumb .current')?.textContent).toContain('נעלי ספורט');
    http.verify(); // no extra request was sent
  });

  it('shows an error with a retry button when the API fails', async () => {
    await respond(null, 500);
    expect(el.querySelector('.status.error')?.textContent).toContain('לא ניתן לטעון');

    el.querySelector<HTMLButtonElement>('.status.error button')!.click(); // "נסו שוב"
    fixture.detectChanges(); // the resource sends the new request on the next change detection
    await respond(PRODUCTS);
    expect(el.querySelectorAll('app-product-card').length).toBe(3);
  });
});

import { ComponentFixture, TestBed } from '@angular/core/testing';
import { provideHttpClient } from '@angular/common/http';
import { HttpTestingController, provideHttpClientTesting } from '@angular/common/http/testing';

import { ProductListPage } from './product-list-page';
import { ProductSummary } from '../../models/product';
import { environment } from '../../../environments/environment';
import { ChatStore } from '../../services/chat-store';

/** Builds a minimal product for the tests. */
function product(id: number, subCategory: string, categoryName = 'הנעלה'): ProductSummary {
  return {
    id,
    name: `מוצר ${id}`,
    brand: 'Stride',
    categoryCode: 'shoes',
    categoryName,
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

  it('highlights the products the assistant recommended and shows them first', async () => {
    await respond(PRODUCTS);

    // The assistant recommends product 3 (through the shared ChatStore, like the chat panel does)
    TestBed.inject(ChatStore).send('מגפיים');
    http.expectOne(`${environment.apiUrl}/chat`).flush({
      reply: 'מצאנו מגף אחד',
      recommendedProducts: [{
        id: 3, name: 'מוצר 3', brand: 'Stride', categoryCode: 'shoes', subCategory: 'מגפיים', gender: 'נשים',
        color: 'חום', price: 100, salePrice: null, finalPrice: 100, isOnSale: false, sizesInStock: ['38'],
        stockInRequestedSize: null,
      }],
    });
    await fixture.whenStable();

    const cards = Array.from(el.querySelectorAll('app-product-card'));
    expect(cards[0].textContent).toContain('מוצר 3');                  // moved to the top
    expect(cards[0].classList.contains('recommended')).toBe(true);     // blue border
    expect(cards[0].textContent).toContain('מומלץ ע"י העוזר');          // badge
    expect(cards.filter((card) => card.classList.contains('recommended')).length).toBe(1);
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

/** The same component on the /sale route: data: { onSale: true } → onSale input. */
describe('ProductListPage on the sale page', () => {
  let fixture: ComponentFixture<ProductListPage>;
  let http: HttpTestingController;
  let el: HTMLElement;

  const SALE = [
    product(4, 'נעלי ספורט', 'הנעלה'),
    product(24, 'שמלות', 'ילדים'),
    product(38, 'שמלות', 'תינוקות'),
  ];

  beforeEach(async () => {
    await TestBed.configureTestingModule({
      imports: [ProductListPage],
      providers: [provideHttpClient(), provideHttpClientTesting()],
    }).compileComponents();

    http = TestBed.inject(HttpTestingController);
    fixture = TestBed.createComponent(ProductListPage);
    fixture.componentRef.setInput('onSale', true); // no "code" — all categories
    el = fixture.nativeElement as HTMLElement;
    fixture.detectChanges();
  });

  it('asks the API for products on sale, without a category', async () => {
    const req = http.expectOne((r) => r.url === `${environment.apiUrl}/products`);
    expect(req.request.params.get('onSale')).toBe('true');
    expect(req.request.params.has('category')).toBe(false);
    req.flush(SALE);
    await fixture.whenStable();

    expect(el.querySelector('.breadcrumb')?.textContent).toContain('מבצעים');
    expect(el.querySelectorAll('app-product-card').length).toBe(3);
  });

  it('groups the filter buttons by category, and filters by it', async () => {
    http.expectOne((r) => r.url === `${environment.apiUrl}/products`).flush(SALE);
    await fixture.whenStable();

    const buttons = Array.from(el.querySelectorAll<HTMLButtonElement>('.filters button'));
    expect(buttons.map((b) => b.textContent?.trim())).toEqual(['הכל', 'הנעלה', 'ילדים', 'תינוקות']);

    buttons.find((b) => b.textContent?.trim() === 'ילדים')!.click();
    await fixture.whenStable();
    expect(el.querySelectorAll('app-product-card').length).toBe(1);
    expect(el.querySelector('.breadcrumb .current')?.textContent).toContain('ילדים');
  });
});

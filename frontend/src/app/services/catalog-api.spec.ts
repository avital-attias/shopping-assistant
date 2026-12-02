import { TestBed } from '@angular/core/testing';
import { provideHttpClient } from '@angular/common/http';
import { HttpTestingController, provideHttpClientTesting } from '@angular/common/http/testing';
import { firstValueFrom } from 'rxjs';

import { CatalogApi } from './catalog-api';
import { environment } from '../../environments/environment';
import { Category } from '../models/category';

/**
 * HttpTestingController is a fake back-end: no real request leaves the test.
 * We check WHICH request was sent, then answer it ourselves with flush().
 */
describe('CatalogApi', () => {
  let api: CatalogApi;
  let http: HttpTestingController;

  beforeEach(() => {
    TestBed.configureTestingModule({
      providers: [provideHttpClient(), provideHttpClientTesting()],
    });
    api = TestBed.inject(CatalogApi);
    http = TestBed.inject(HttpTestingController);
  });

  // Fails the test if a request was sent that the test did not expect
  afterEach(() => http.verify());

  it('getCategories sends GET /categories and returns the data', async () => {
    const fake: Category[] = [{ id: 1, code: 'shoes', name: 'הנעלה', productCount: 17 }];

    const result = firstValueFrom(api.getCategories()); // subscribing sends the request
    const req = http.expectOne(`${environment.apiUrl}/categories`);
    expect(req.request.method).toBe('GET');
    req.flush(fake); // the fake server answers

    expect(await result).toEqual(fake);
  });

  it('getProducts sends only the filters that were given', () => {
    api.getProducts({ category: 'kids', onSale: true }).subscribe();
    const req = http.expectOne((r) => r.url === `${environment.apiUrl}/products`);
    expect(req.request.params.get('category')).toBe('kids');
    expect(req.request.params.get('onSale')).toBe('true');
    req.flush([]);

    api.getProducts().subscribe();
    const noFilters = http.expectOne((r) => r.url === `${environment.apiUrl}/products`);
    expect(noFilters.request.params.keys()).toEqual([]);
    noFilters.flush([]);
  });
});

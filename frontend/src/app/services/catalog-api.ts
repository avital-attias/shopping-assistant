import { HttpClient, HttpParams } from '@angular/common/http';
import { Injectable, inject } from '@angular/core';
import { Observable } from 'rxjs';

import { environment } from '../../environments/environment';
import { Category } from '../models/category';
import { ProductDetails, ProductFilter, ProductSummary } from '../models/product';

/**
 * Calls the catalog endpoints of the .NET API.
 *
 * providedIn: 'root' = one shared instance for the whole app (like AddSingleton in .NET).
 * Components get it with inject(CatalogApi).
 *
 * Every method returns an Observable: the HTTP request is NOT sent when the method is called,
 * only when someone subscribes to it (e.g. toSignal in a component).
 */
@Injectable({ providedIn: 'root' })
export class CatalogApi {
  // inject() = dependency injection, like a constructor parameter in C#
  private readonly http = inject(HttpClient);
  private readonly baseUrl = environment.apiUrl;

  /** GET /api/categories */
  getCategories(): Observable<Category[]> {
    return this.http.get<Category[]>(`${this.baseUrl}/categories`);
  }

  /** GET /api/products?category=…&onSale=… — only the filters that were given are sent. */
  getProducts(filter: ProductFilter = {}): Observable<ProductSummary[]> {
    let params = new HttpParams();
    if (filter.category) params = params.set('category', filter.category);
    if (filter.onSale !== undefined) params = params.set('onSale', filter.onSale);

    return this.http.get<ProductSummary[]>(`${this.baseUrl}/products`, { params });
  }

  /** GET /api/products/{id} */
  getProduct(id: number): Observable<ProductDetails> {
    return this.http.get<ProductDetails>(`${this.baseUrl}/products/${id}`);
  }
}

/**
 * Product types — match the DTOs in the .NET API (ShopApi/Dtos).
 * Interfaces exist only while writing code (type checking); they disappear at runtime.
 */

/** A product card in the grid — matches ProductSummaryDto. */
export interface ProductSummary {
  id: number;
  name: string;
  brand: string;
  categoryCode: string;
  categoryName: string;
  subCategory: string;
  price: number;
  /** null when the product is not on sale (decimal? in C#). */
  salePrice: number | null;
  /** What the customer pays: salePrice if on sale, otherwise price. */
  finalPrice: number;
  isOnSale: boolean;
  imageUrl: string | null;
  /** Sizes in stock, in display order. */
  availableSizes: string[];
}

/** One size of a product and its stock — matches SizeStockDto. */
export interface SizeStock {
  size: string;
  stock: number;
  inStock: boolean;
}

/** Full details of one product — matches ProductDetailsDto. */
export interface ProductDetails extends Omit<ProductSummary, 'availableSizes'> {
  gender: string;
  color: string;
  description: string;
  sizes: SizeStock[];
}

/** Optional filters for the product list (GET /api/products?category=…&onSale=…). */
export interface ProductFilter {
  category?: string;
  onSale?: boolean;
}

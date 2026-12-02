/**
 * A store category — matches CategoryDto in the .NET API.
 * Field names are camelCase because that is how ASP.NET writes JSON.
 */
export interface Category {
  id: number;
  /** Stable English key, e.g. "shoes" — used in URLs. */
  code: string;
  /** Hebrew display name, e.g. "הנעלה". */
  name: string;
  productCount: number;
}

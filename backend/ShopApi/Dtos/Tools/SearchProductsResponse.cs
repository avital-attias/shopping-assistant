namespace ShopApi.Dtos.Tools;

/// <summary>
/// Result of a product search.
/// </summary>
/// <param name="TotalMatches">How many products match in total (may be more than returned, see Limit).</param>
/// <param name="Matches">The matching products, cheapest first.</param>
public record SearchProductsResponse(
    int TotalMatches,
    List<ProductMatchDto> Matches);

/// <summary>A product that matches the search — only in-stock information.</summary>
/// <param name="SizesInStock">All sizes of this product that are currently in stock.</param>
/// <param name="StockInRequestedSize">Units in stock in the requested size, or null when no size was requested.</param>
public record ProductMatchDto(
    int Id,
    string Name,
    string Brand,
    string CategoryCode,
    string SubCategory,
    string Gender,
    string Color,
    decimal Price,
    decimal? SalePrice,
    decimal FinalPrice,
    bool IsOnSale,
    List<string> SizesInStock,
    int? StockInRequestedSize);

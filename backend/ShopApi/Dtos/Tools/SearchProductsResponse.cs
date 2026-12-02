namespace ShopApi.Dtos.Tools;

/// <summary>
/// Result of a product search.
/// </summary>
/// <param name="TotalMatches">How many products match in total (may be more than returned, see Limit).</param>
/// <param name="Matches">The matching products, cheapest first.</param>
/// <param name="NearMisses">
/// Only when nothing matched (otherwise null): for each filter that was sent,
/// how many products would match if only that filter were removed.
/// Lets the assistant suggest a sensible alternative instead of just "no results".
/// </param>
public record SearchProductsResponse(
    int TotalMatches,
    List<ProductMatchDto> Matches,
    List<NearMissDto>? NearMisses);

/// <summary>What happens if one filter is dropped.</summary>
/// <param name="RemovedFilter">The filter name as in the request, e.g. "maxPrice".</param>
/// <param name="Matches">How many in-stock products match without this filter.</param>
/// <param name="CheapestPrice">Lowest final price among them, or null when there are none.</param>
public record NearMissDto(string RemovedFilter, int Matches, decimal? CheapestPrice);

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

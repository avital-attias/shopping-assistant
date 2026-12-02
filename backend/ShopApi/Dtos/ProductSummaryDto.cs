namespace ShopApi.Dtos;

/// <summary>
/// A short view of a product — what a product card in the grid needs.
/// </summary>
/// <param name="CategoryCode">English category key, e.g. "shoes".</param>
/// <param name="FinalPrice">The price the customer pays: SalePrice if on sale, otherwise Price.</param>
/// <param name="AvailableSizes">Sizes that are in stock, in display order.</param>
public record ProductSummaryDto(
    int Id,
    string Name,
    string Brand,
    string CategoryCode,
    string CategoryName,
    string SubCategory,
    decimal Price,
    decimal? SalePrice,
    decimal FinalPrice,
    bool IsOnSale,
    string? ImageUrl,
    List<string> AvailableSizes);

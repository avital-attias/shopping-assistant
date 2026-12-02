namespace ShopApi.Dtos;

/// <summary>
/// Full details of a single product, including stock for every size.
/// </summary>
public record ProductDetailsDto(
    int Id,
    string Name,
    string Brand,
    string CategoryCode,
    string CategoryName,
    string SubCategory,
    string Gender,
    string Color,
    string Description,
    decimal Price,
    decimal? SalePrice,
    decimal FinalPrice,
    bool IsOnSale,
    string? ImageUrl,
    List<SizeStockDto> Sizes);

/// <summary>One size of a product and its stock.</summary>
public record SizeStockDto(string Size, int Stock, bool InStock);

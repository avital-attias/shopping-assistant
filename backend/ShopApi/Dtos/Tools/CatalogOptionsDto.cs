namespace ShopApi.Dtos.Tools;

/// <summary>
/// Everything the AI model needs to know about what the store sells,
/// so it can turn free text ("סניקרס לבנות") into exact filter values.
/// </summary>
public record CatalogOptionsDto(
    List<CategoryOptionsDto> Categories,
    List<string> Genders,
    List<string> Colors,
    List<string> Brands);

/// <summary>The sub-categories, sizes and price range that exist inside one category.</summary>
/// <param name="MinPrice">The cheapest final price in this category (sale price if on sale).</param>
/// <param name="MaxPrice">The most expensive final price in this category.</param>
public record CategoryOptionsDto(
    string Code,
    string Name,
    List<string> SubCategories,
    List<string> Sizes,
    decimal MinPrice,
    decimal MaxPrice);

namespace ShopApi.Dtos.Tools;

/// <summary>
/// Everything the AI model needs to know about what the store sells,
/// so it can turn free text ("סניקרס לבנות") into exact filter values.
/// </summary>
public record CatalogOptionsDto(
    List<CategoryOptionsDto> Categories,
    List<string> Genders,
    List<string> Colors,
    List<string> Brands,
    decimal MinPrice,
    decimal MaxPrice);

/// <summary>The sub-categories and sizes that exist inside one category.</summary>
public record CategoryOptionsDto(
    string Code,
    string Name,
    List<string> SubCategories,
    List<string> Sizes);

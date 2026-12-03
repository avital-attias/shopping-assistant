namespace ShopApi.Dtos;

/// <summary>
/// A category as returned by the API (e.g. for the site's navigation menu).
/// </summary>
/// <param name="Code">Stable English key, e.g. "shoes" — used in URLs and filters.</param>
/// <param name="Name">Hebrew display name, e.g. "נעלי ילדים".</param>
/// <param name="ProductCount">How many products the category has.</param>
public record CategoryDto(int Id, string Code, string Name, int ProductCount);

namespace ShopApi.Models;

/// <summary>
/// A top-level store section (maps to dbo.Categories).
/// </summary>
public class Category
{
    public int Id { get; set; }

    /// <summary>Stable English key used by code and AI tools, e.g. "shoes".</summary>
    public string Code { get; set; } = string.Empty;

    /// <summary>Hebrew display name, e.g. "נעלי ילדים".</summary>
    public string Name { get; set; } = string.Empty;

    public List<Product> Products { get; set; } = [];
}

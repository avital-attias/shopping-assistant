using System.ComponentModel.DataAnnotations;

namespace ShopApi.Dtos.Tools;

/// <summary>
/// Search filters sent by the AI model. Every field is optional —
/// a field that is not sent (null) does not filter anything.
/// Values should come from /api/tools/catalog-options.
/// </summary>
/// <remarks>
/// A record with init properties: immutable, and "with" makes a copy
/// with one filter removed (used for near-miss diagnostics).
/// </remarks>
public record SearchProductsRequest
{
    /// <summary>Category code: "shoes", "kids" or "babies".</summary>
    public string? Category { get; init; }

    /// <summary>Exact sub-category, e.g. "נעלי ספורט".</summary>
    public string? SubCategory { get; init; }

    /// <summary>Exact size label, e.g. "38", "5-6", "6-12M". Only products with this size in stock are returned.</summary>
    public string? Size { get; init; }

    [Range(0, 100_000)]
    public decimal? MinPrice { get; init; }

    /// <summary>Maximum price the customer pays (compared to the final, after-sale price).</summary>
    [Range(0, 100_000)]
    public decimal? MaxPrice { get; init; }

    public string? Color { get; init; }

    /// <summary>"נשים", "גברים", "בנות"… Unisex products (יוניסקס) always match too.</summary>
    public string? Gender { get; init; }

    /// <summary>true = only products on sale.</summary>
    public bool? OnSaleOnly { get; init; }

    /// <summary>Free text searched in the name, description and sub-category.</summary>
    [MaxLength(50)]
    public string? Text { get; init; }

    /// <summary>Maximum number of products to return (1–20).</summary>
    [Range(1, 20)]
    public int Limit { get; init; } = 10;
}

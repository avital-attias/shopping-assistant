namespace ShopApi.Models;

/// <summary>
/// A product in the catalog (maps to dbo.Products).
/// </summary>
public class Product
{
    public int Id { get; set; }

    public int CategoryId { get; set; }
    public Category Category { get; set; } = null!;

    public string SubCategory { get; set; } = string.Empty;
    public string Name { get; set; } = string.Empty;
    public string Brand { get; set; } = string.Empty;
    public string Gender { get; set; } = string.Empty;
    public string Color { get; set; } = string.Empty;

    public decimal Price { get; set; }

    /// <summary>Sale price, or null when the product is not on sale.</summary>
    public decimal? SalePrice { get; set; }

    /// <summary>
    /// Computed by the database: SalePrice if set, otherwise Price.
    /// Read-only in code — SQL Server calculates it.
    /// </summary>
    public decimal FinalPrice { get; private set; }

    public string Description { get; set; } = string.Empty;
    public string? ImageUrl { get; set; }

    public List<ProductSize> Sizes { get; set; } = [];
}

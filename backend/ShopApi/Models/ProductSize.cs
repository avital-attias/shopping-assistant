namespace ShopApi.Models;

/// <summary>
/// One size of a product and how many units are in stock (maps to dbo.ProductSizes).
/// </summary>
public class ProductSize
{
    public int Id { get; set; }

    public int ProductId { get; set; }
    public Product Product { get; set; } = null!;

    /// <summary>Text, because sizes differ by category: "38", "5-6", "6-12M", "אחידה".</summary>
    public string Size { get; set; } = string.Empty;

    /// <summary>Natural display order of the sizes.</summary>
    public int SortOrder { get; set; }

    public int Stock { get; set; }
}

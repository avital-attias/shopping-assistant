using Microsoft.EntityFrameworkCore;
using ShopApi.Data;
using ShopApi.Dtos.Tools;

namespace ShopApi.Services;

/// <summary>
/// The business logic behind the AI tools.
/// Kept out of the controller so it can be tested without HTTP.
/// Registered as Scoped because it uses the (Scoped) DbContext.
/// </summary>
public class ProductSearchService(ShopDbContext db)
{
    /// <summary>Lists the values that exist in the catalog (categories, sizes, colors…).</summary>
    public async Task<CatalogOptionsDto> GetCatalogOptionsAsync(CancellationToken ct)
    {
        // Flat DISTINCT queries — simple SQL — grouped per category in memory below.
        var categories = await db.Categories
            .OrderBy(c => c.Id)
            .Select(c => new { c.Code, c.Name })
            .ToListAsync(ct);

        var subCategories = await db.Products
            .Select(p => new { p.Category.Code, p.SubCategory })
            .Distinct()
            .ToListAsync(ct);

        var sizes = await db.ProductSizes
            .Select(s => new { s.Product.Category.Code, s.Size })
            .Distinct()
            .ToListAsync(ct);

        var genders = await db.Products.Select(p => p.Gender).Distinct().OrderBy(g => g).ToListAsync(ct);
        var colors = await db.Products.Select(p => p.Color).Distinct().OrderBy(c => c).ToListAsync(ct);
        var brands = await db.Products.Select(p => p.Brand).Distinct().OrderBy(b => b).ToListAsync(ct);
        var minPrice = await db.Products.MinAsync(p => p.FinalPrice, ct);
        var maxPrice = await db.Products.MaxAsync(p => p.FinalPrice, ct);

        // Sorting sizes naturally needs C# logic, so it happens in memory after the query.
        return new CatalogOptionsDto(
            categories.Select(c => new CategoryOptionsDto(
                c.Code,
                c.Name,
                subCategories.Where(x => x.Code == c.Code).Select(x => x.SubCategory).Order().ToList(),
                SizeOrder.Sort(sizes.Where(x => x.Code == c.Code).Select(x => x.Size)).ToList()))
                .ToList(),
            genders,
            colors,
            brands,
            minPrice,
            maxPrice);
    }
}

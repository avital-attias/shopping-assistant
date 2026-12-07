using Microsoft.EntityFrameworkCore;
using ShopApi.Data;
using ShopApi.Dtos.Tools;
using ShopApi.Models;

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

        // The price range of every category, in one GROUP BY query
        var prices = await db.Products
            .GroupBy(p => p.Category.Code)
            .Select(g => new { Code = g.Key, Min = g.Min(p => p.FinalPrice), Max = g.Max(p => p.FinalPrice) })
            .ToDictionaryAsync(x => x.Code, ct);

        // Sorting sizes naturally needs C# logic, so it happens in memory after the query.
        return new CatalogOptionsDto(
            categories.Select(c => new CategoryOptionsDto(
                c.Code,
                c.Name,
                subCategories.Where(x => x.Code == c.Code).Select(x => x.SubCategory).Order().ToList(),
                SizeOrder.Sort(sizes.Where(x => x.Code == c.Code).Select(x => x.Size)).ToList(),
                prices.GetValueOrDefault(c.Code)?.Min ?? 0,     // 0 = a category with no products yet
                prices.GetValueOrDefault(c.Code)?.Max ?? 0))
                .ToList(),
            genders,
            colors,
            brands);
    }

    /// <summary>
    /// Searches products that are in stock and match all the given filters.
    /// </summary>
    public async Task<SearchProductsResponse> SearchAsync(SearchProductsRequest request, CancellationToken ct)
    {
        var query = ApplyFilters(db.Products, request);

        var total = await query.CountAsync(ct);

        var size = request.Size;
        var matches = await query
            .OrderBy(p => p.FinalPrice).ThenBy(p => p.Id)
            .Take(request.Limit)
            .Select(p => new ProductMatchDto(
                p.Id,
                p.Name,
                p.Brand,
                p.Category.Code,
                p.SubCategory,
                p.Gender,
                p.Color,
                p.Price,
                p.SalePrice,
                p.FinalPrice,
                p.SalePrice != null,
                p.Sizes.Where(s => s.Stock > 0).OrderBy(s => s.SortOrder).Select(s => s.Size).ToList(),
                size == null ? null : p.Sizes.Where(s => s.Size == size).Select(s => (int?)s.Stock).FirstOrDefault()))
            .ToListAsync(ct);

        // Nothing found — explain which filter is "to blame".
        var nearMisses = total == 0 ? await GetNearMissesAsync(request, ct) : null;

        return new SearchProductsResponse(total, matches, nearMisses);
    }

    /// <summary>
    /// For every filter that was sent, re-runs the search without that one filter
    /// and reports how many products would match and the cheapest price.
    /// Example: sport shoes, size 38, up to 200 → 0 results, but without maxPrice → 2 (from 249).
    /// </summary>
    private async Task<List<NearMissDto>> GetNearMissesAsync(SearchProductsRequest r, CancellationToken ct)
    {
        // Each entry: the filter's name, whether it was sent, and a copy of the request without it.
        // "with" creates a new record with one property changed — the original stays untouched.
        (string Name, bool IsSet, SearchProductsRequest Relaxed)[] candidates =
        [
            ("category",    !string.IsNullOrWhiteSpace(r.Category),    r with { Category = null }),
            ("subCategory", !string.IsNullOrWhiteSpace(r.SubCategory), r with { SubCategory = null }),
            ("size",        !string.IsNullOrWhiteSpace(r.Size),        r with { Size = null }),
            ("minPrice",    r.MinPrice is not null,                    r with { MinPrice = null }),
            ("maxPrice",    r.MaxPrice is not null,                    r with { MaxPrice = null }),
            ("color",       !string.IsNullOrWhiteSpace(r.Color),       r with { Color = null }),
            ("gender",      !string.IsNullOrWhiteSpace(r.Gender),      r with { Gender = null }),
            ("onSaleOnly",  r.OnSaleOnly == true,                      r with { OnSaleOnly = null }),
            ("text",        !string.IsNullOrWhiteSpace(r.Text),        r with { Text = null }),
        ];

        var result = new List<NearMissDto>();

        // Sequential on purpose: a DbContext cannot run two queries at the same time.
        foreach (var (name, isSet, relaxed) in candidates.Where(c => c.IsSet))
        {
            var query = ApplyFilters(db.Products, relaxed);
            var count = await query.CountAsync(ct);
            var cheapest = count > 0 ? await query.MinAsync(p => (decimal?)p.FinalPrice, ct) : null;
            result.Add(new NearMissDto(name, count, cheapest));
        }

        return result;
    }

    /// <summary>
    /// Adds a WHERE clause for every filter that was sent.
    /// Builds the query only — nothing runs against the database here.
    /// </summary>
    private static IQueryable<Product> ApplyFilters(IQueryable<Product> query, SearchProductsRequest r)
    {
        // Stock rule — always applied: never offer something that cannot be bought.
        if (!string.IsNullOrWhiteSpace(r.Size))
            query = query.Where(p => p.Sizes.Any(s => s.Size == r.Size && s.Stock > 0));
        else
            query = query.Where(p => p.Sizes.Any(s => s.Stock > 0));

        if (!string.IsNullOrWhiteSpace(r.Category))
            query = query.Where(p => p.Category.Code == r.Category);

        if (!string.IsNullOrWhiteSpace(r.SubCategory))
            query = query.Where(p => p.SubCategory == r.SubCategory);

        if (r.MinPrice is not null)
            query = query.Where(p => p.FinalPrice >= r.MinPrice);

        if (r.MaxPrice is not null)
            query = query.Where(p => p.FinalPrice <= r.MaxPrice);

        if (!string.IsNullOrWhiteSpace(r.Color))
            query = query.Where(p => p.Color == r.Color);

        // A unisex product suits everyone, so it matches any gender filter.
        if (!string.IsNullOrWhiteSpace(r.Gender))
            query = query.Where(p => p.Gender == r.Gender || p.Gender == Unisex);

        if (r.OnSaleOnly == true)
            query = query.Where(p => p.SalePrice != null);

        if (!string.IsNullOrWhiteSpace(r.Text))
            query = query.Where(p =>
                p.Name.Contains(r.Text) ||
                p.Description.Contains(r.Text) ||
                p.SubCategory.Contains(r.Text));

        return query;
    }

    private const string Unisex = "יוניסקס";
}

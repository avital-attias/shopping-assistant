using Microsoft.AspNetCore.Mvc;
using Microsoft.EntityFrameworkCore;
using ShopApi.Data;
using ShopApi.Dtos;

namespace ShopApi.Controllers;

/// <summary>
/// The product catalog — used by the website to show products.
/// </summary>
[ApiController]
[Route("api/[controller]")]
public class ProductsController(ShopDbContext db) : ControllerBase
{
    // GET /api/products
    // GET /api/products?category=shoes
    // GET /api/products?category=kids&onSale=true
    [HttpGet]
    public async Task<ActionResult<List<ProductSummaryDto>>> GetAll(
        [FromQuery] string? category,
        [FromQuery] bool? onSale,
        CancellationToken ct)
    {
        // IQueryable: nothing runs yet — we only build up the query.
        var query = db.Products.AsQueryable();

        // Optional filters are added only when the parameter was sent.
        if (!string.IsNullOrWhiteSpace(category))
            query = query.Where(p => p.Category.Code == category);

        if (onSale is not null)
            query = query.Where(p => (p.SalePrice != null) == onSale);

        // The SQL is sent to the database only here, at ToListAsync.
        var products = await query
            .OrderBy(p => p.CategoryId).ThenBy(p => p.Id)
            .Select(p => new ProductSummaryDto(
                p.Id,
                p.Name,
                p.Brand,
                p.Category.Code,
                p.Category.Name,
                p.SubCategory,
                p.Price,
                p.SalePrice,
                p.FinalPrice,
                p.SalePrice != null,
                p.ImageUrl,
                p.Sizes
                    .Where(s => s.Stock > 0)
                    .OrderBy(s => s.SortOrder)
                    .Select(s => s.Size)
                    .ToList()))
            .ToListAsync(ct);

        return Ok(products);
    }

    // GET /api/products/5
    // ":int" is a route constraint — /api/products/abc will not match this action.
    [HttpGet("{id:int}")]
    public async Task<ActionResult<ProductDetailsDto>> GetById(int id, CancellationToken ct)
    {
        var product = await db.Products
            .Where(p => p.Id == id)
            .Select(p => new ProductDetailsDto(
                p.Id,
                p.Name,
                p.Brand,
                p.Category.Code,
                p.Category.Name,
                p.SubCategory,
                p.Gender,
                p.Color,
                p.Description,
                p.Price,
                p.SalePrice,
                p.FinalPrice,
                p.SalePrice != null,
                p.ImageUrl,
                p.Sizes
                    .OrderBy(s => s.SortOrder)
                    .Select(s => new SizeStockDto(s.Size, s.Stock, s.Stock > 0))
                    .ToList()))
            .FirstOrDefaultAsync(ct);

        // 404 when there is no product with this id
        if (product is null)
            return NotFound(new { message = $"Product {id} was not found." });

        return Ok(product);
    }
}

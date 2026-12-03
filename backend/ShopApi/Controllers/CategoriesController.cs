using Microsoft.AspNetCore.Mvc;
using Microsoft.EntityFrameworkCore;
using ShopApi.Data;
using ShopApi.Dtos;

namespace ShopApi.Controllers;

/// <summary>
/// Store categories (נעלי ילדים, בגדי ילדים, תינוקות).
/// </summary>
[ApiController]
[Route("api/[controller]")]
public class CategoriesController(ShopDbContext db) : ControllerBase
{
    // GET /api/categories
    [HttpGet]
    public async Task<ActionResult<List<CategoryDto>>> GetAll(CancellationToken ct)
    {
        // Projection: EF turns this Select into one SQL query that returns
        // only these columns (the product count becomes a sub-query).
        var categories = await db.Categories
            .OrderBy(c => c.Id)
            .Select(c => new CategoryDto(c.Id, c.Code, c.Name, c.Products.Count))
            .ToListAsync(ct);

        return Ok(categories);
    }
}

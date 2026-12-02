using Microsoft.AspNetCore.Mvc;
using Microsoft.EntityFrameworkCore;
using ShopApi.Data;

namespace ShopApi.Controllers;

/// <summary>
/// Health check: confirms the API is up and can reach the database.
/// Useful locally and later for the cloud platform's health probes.
/// </summary>
[ApiController]
[Route("api/[controller]")]
public class HealthController(ShopDbContext db) : ControllerBase
{
    // GET /api/health
    [HttpGet]
    public async Task<IActionResult> Get(CancellationToken ct)
    {
        try
        {
            var categories = await db.Categories.CountAsync(ct);
            var products = await db.Products.CountAsync(ct);
            var unitsInStock = await db.ProductSizes.SumAsync(s => s.Stock, ct);

            return Ok(new
            {
                status = "healthy",
                database = "connected",
                categories,
                products,
                unitsInStock
            });
        }
        catch (Exception ex)
        {
            return StatusCode(StatusCodes.Status503ServiceUnavailable, new
            {
                status = "unhealthy",
                database = "unreachable",
                error = ex.Message
            });
        }
    }
}

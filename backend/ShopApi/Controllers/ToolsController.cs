using Microsoft.AspNetCore.Mvc;
using ShopApi.Dtos.Tools;
using ShopApi.Services;

namespace ShopApi.Controllers;

/// <summary>
/// Endpoints used as "tools" by the AI shopping assistant (called from the Python service).
/// The controller stays thin: it only handles HTTP and delegates to ProductSearchService.
/// </summary>
[ApiController]
[Route("api/tools")]
public class ToolsController(ProductSearchService search) : ControllerBase
{
    // GET /api/tools/catalog-options
    [HttpGet("catalog-options")]
    public async Task<ActionResult<CatalogOptionsDto>> GetCatalogOptions(CancellationToken ct)
        => Ok(await search.GetCatalogOptionsAsync(ct));

    // POST /api/tools/search-products
    // [FromBody]: the filters arrive as JSON in the request body.
    // Invalid input (e.g. negative price, limit > 20) never reaches this code —
    // [ApiController] checks the [Range]/[MaxLength] attributes and returns 400.
    [HttpPost("search-products")]
    public async Task<ActionResult<SearchProductsResponse>> SearchProducts(
        [FromBody] SearchProductsRequest request,
        CancellationToken ct)
        => Ok(await search.SearchAsync(request, ct));
}

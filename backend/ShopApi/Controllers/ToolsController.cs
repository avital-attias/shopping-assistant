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
}

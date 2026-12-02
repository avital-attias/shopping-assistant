using System.Net;
using Microsoft.AspNetCore.Mvc;
using ShopApi.Dtos.Chat;
using ShopApi.Services;

namespace ShopApi.Controllers;

/// <summary>
/// The chat endpoint the Angular site calls. It forwards the conversation to the Python AI service,
/// so the browser talks only to this API (the AI service and the Gemini key stay hidden behind it).
/// </summary>
[ApiController]
[Route("api/chat")]
public class ChatController(AiServiceClient ai, ILogger<ChatController> logger) : ControllerBase
{
    private const string UnavailableMessage = "העוזר אינו זמין כרגע, נסו שוב בעוד רגע.";

    // POST /api/chat
    // Invalid input (no messages, unknown role, text too long) never reaches this code —
    // [ApiController] checks the attributes on ChatRequest and returns 400.
    [HttpPost]
    public async Task<ActionResult<ChatResponse>> Chat([FromBody] ChatRequest request, CancellationToken ct)
    {
        try
        {
            return Ok(await ai.ChatAsync(request, ct));
        }
        catch (AiServiceException ex) when (ex.StatusCode is HttpStatusCode.ServiceUnavailable or HttpStatusCode.BadGateway)
        {
            // Gemini is busy (503) or the AI service could not reach our tools (502): pass its Hebrew message on
            logger.LogWarning("AI service returned {Status}", (int)ex.StatusCode);
            return Problem(detail: ex.Detail ?? UnavailableMessage, statusCode: (int)ex.StatusCode);
        }
        catch (AiServiceException ex)
        {
            // Any other error status is a bug between the two services, not something the customer can fix
            logger.LogError(ex, "AI service error");
            return Problem(detail: UnavailableMessage, statusCode: StatusCodes.Status502BadGateway);
        }
        catch (HttpRequestException ex)
        {
            // The AI service is not running / not reachable
            logger.LogError(ex, "AI service unreachable");
            return Problem(detail: UnavailableMessage, statusCode: StatusCodes.Status502BadGateway);
        }
        catch (TaskCanceledException) when (!ct.IsCancellationRequested)
        {
            // Our HttpClient timeout ran out (not the browser closing the request)
            logger.LogWarning("AI service timed out");
            return Problem(detail: UnavailableMessage, statusCode: StatusCodes.Status504GatewayTimeout);
        }
    }
}

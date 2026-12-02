using System.Net;
using System.Text.Json;
using ShopApi.Dtos.Chat;

namespace ShopApi.Services;

/// <summary>
/// Calls the Python AI service (POST /chat).
/// A "typed HttpClient": registered with AddHttpClient in Program.cs, which gives it
/// an HttpClient with the right base address and timeout, and manages its connections.
/// </summary>
public class AiServiceClient(HttpClient http)
{
    public async Task<ChatResponse> ChatAsync(ChatRequest request, CancellationToken ct)
    {
        // PostAsJsonAsync writes the JSON in camelCase ({"messages":[{"role":..,"text":..}]}),
        // which is what the Python service expects.
        using var response = await http.PostAsJsonAsync("chat", request, ct);

        if (response.IsSuccessStatusCode)
        {
            var reply = await response.Content.ReadFromJsonAsync<ChatResponse>(ct);
            return reply ?? throw new AiServiceException(HttpStatusCode.BadGateway, null);
        }

        // Python sends errors as {"detail": "..."}; for 502/503 the detail is a Hebrew message for the customer
        throw new AiServiceException(response.StatusCode, await ReadDetailAsync(response, ct));
    }

    private static async Task<string?> ReadDetailAsync(HttpResponseMessage response, CancellationToken ct)
    {
        try
        {
            using var json = await JsonDocument.ParseAsync(await response.Content.ReadAsStreamAsync(ct), cancellationToken: ct);
            return json.RootElement.TryGetProperty("detail", out var detail) && detail.ValueKind == JsonValueKind.String
                ? detail.GetString()
                : null;
        }
        catch (JsonException)
        {
            return null; // not JSON (e.g. a proxy error page) — no message to pass on
        }
    }
}

/// <summary>The AI service answered with an error status.</summary>
public class AiServiceException(HttpStatusCode statusCode, string? detail)
    : Exception($"The AI service returned {(int)statusCode}: {detail}")
{
    public HttpStatusCode StatusCode { get; } = statusCode;
    public string? Detail { get; } = detail;
}

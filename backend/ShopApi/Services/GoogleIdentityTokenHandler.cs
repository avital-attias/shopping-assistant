using System.Net.Http.Headers;

namespace ShopApi.Services;

/// <summary>
/// Adds a Google identity token to every request to the AI service — used only in the cloud.
///
/// In Cloud Run the AI service is private: Cloud Run lets a request in only if it carries
/// a valid identity token of a service account that is allowed to call it.
/// This API runs on Cloud Run too, so it can ask Google's "metadata server" for such a token
/// (no password or key file: Google knows which service is asking).
///
/// A DelegatingHandler is a step in HttpClient's pipeline (like middleware, but for outgoing requests):
/// it runs before every request that AiServiceClient sends.
/// </summary>
public class GoogleIdentityTokenHandler(IHttpClientFactory httpClientFactory, string audience) : DelegatingHandler
{
    // The metadata server exists only inside Google Cloud. "audience" = which service the token is for.
    private const string TokenUrl =
        "http://metadata.google.internal/computeMetadata/v1/instance/service-accounts/default/identity?audience=";

    // A token is valid for 1 hour; we reuse it for 50 minutes, then ask for a new one.
    private static readonly TimeSpan TokenLifetime = TimeSpan.FromMinutes(50);

    private string? _token;
    private DateTimeOffset _expiresAt;
    private readonly SemaphoreSlim _lock = new(1, 1);   // only one request asks for a new token at a time

    protected override async Task<HttpResponseMessage> SendAsync(HttpRequestMessage request, CancellationToken ct)
    {
        // "Authorization: Bearer <token>" — the header Cloud Run checks
        request.Headers.Authorization = new AuthenticationHeaderValue("Bearer", await GetTokenAsync(ct));
        return await base.SendAsync(request, ct);   // continue to the next step: actually sending the request
    }

    private async Task<string> GetTokenAsync(CancellationToken ct)
    {
        await _lock.WaitAsync(ct);
        try
        {
            if (_token is null || DateTimeOffset.UtcNow >= _expiresAt)
            {
                using var tokenRequest = new HttpRequestMessage(HttpMethod.Get, TokenUrl + Uri.EscapeDataString(audience));
                tokenRequest.Headers.Add("Metadata-Flavor", "Google");   // required by the metadata server

                using var response = await httpClientFactory.CreateClient().SendAsync(tokenRequest, ct);
                response.EnsureSuccessStatusCode();

                _token = await response.Content.ReadAsStringAsync(ct);   // the answer is the token itself
                _expiresAt = DateTimeOffset.UtcNow + TokenLifetime;
            }
            return _token;
        }
        finally
        {
            _lock.Release();
        }
    }
}

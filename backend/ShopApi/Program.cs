using Microsoft.EntityFrameworkCore;
using Scalar.AspNetCore;
using ShopApi.Data;
using ShopApi.Services;

var builder = WebApplication.CreateBuilder(args);

// Add services to the container.

// Database: connection string comes from appsettings.json ("ConnectionStrings:ShopDb").
// In the cloud it will be overridden by an environment variable.
builder.Services.AddDbContext<ShopDbContext>(options =>
    options.UseSqlServer(builder.Configuration.GetConnectionString("ShopDb")));

// Business logic for the AI tools. Scoped = one instance per request (like the DbContext it uses).
builder.Services.AddScoped<ProductSearchService>();

// The Python AI service (behind POST /api/chat). A typed HttpClient: IHttpClientFactory creates it
// with this base address and timeout, and reuses its connections. The URL comes from configuration
// ("AiService:BaseUrl"), so the cloud address is set with an environment variable — no code change.
var aiServiceUrl = builder.Configuration["AiService:BaseUrl"]
    ?? throw new InvalidOperationException("Missing configuration: AiService:BaseUrl");
var aiServiceClient = builder.Services.AddHttpClient<AiServiceClient>(client =>
{
    client.BaseAddress = new Uri(aiServiceUrl.TrimEnd('/') + "/");
    // Longer than the AI service needs in the worst case (Gemini retries), shorter than "forever"
    client.Timeout = TimeSpan.FromSeconds(90);
});

// In the cloud the AI service is private: every request to it needs a Google identity token.
// Turned on only by configuration (AiService__UseGoogleIdentityToken=true in Cloud Run),
// so locally nothing changes — there is no Google metadata server on this computer.
if (builder.Configuration.GetValue<bool>("AiService:UseGoogleIdentityToken"))
{
    // The token's "audience" is the AI service's address, e.g. https://ai-service-xxxx.run.app
    var audience = aiServiceUrl.TrimEnd('/');
    aiServiceClient.AddHttpMessageHandler(services =>
        new GoogleIdentityTokenHandler(services.GetRequiredService<IHttpClientFactory>(), audience));
}

// CORS: which websites (origins) may call this API from a browser.
// The list comes from configuration ("Cors:AllowedOrigins"), so the cloud
// site's address can be added later with an environment variable — no code change.
var allowedOrigins = builder.Configuration.GetSection("Cors:AllowedOrigins").Get<string[]>() ?? [];
builder.Services.AddCors(options =>
    options.AddPolicy("Frontend", policy =>
        policy.WithOrigins(allowedOrigins)
              .AllowAnyHeader()
              .AllowAnyMethod()));

builder.Services.AddControllers();
// Learn more about configuring OpenAPI at https://aka.ms/aspnet/openapi
builder.Services.AddOpenApi();

var app = builder.Build();

// Configure the HTTP request pipeline.
// API documentation — only in Development (not exposed in production):
//   /openapi/v1.json  the machine-readable description of all endpoints
//   /scalar           a web page that shows it and lets you send requests
if (app.Environment.IsDevelopment())
{
    app.MapOpenApi();
    app.MapScalarApiReference();
}

app.UseHttpsRedirection();

// Must come before the endpoints (MapControllers) so CORS headers are added
// to every API response, including browser "preflight" OPTIONS requests.
app.UseCors("Frontend");

app.UseAuthorization();

// The Angular site's files (index.html, JS, CSS, product images) from the wwwroot folder.
// In the cloud image the Dockerfile copies the built site there; locally there is no wwwroot,
// so nothing changes (Angular keeps running on its own with ng serve).
//   UseDefaultFiles: "/" → "/index.html"     UseStaticFiles: serves the files themselves
app.UseDefaultFiles();
app.UseStaticFiles();

app.MapControllers();

// An unknown /api/... address is a real 404 (not the site's page)
app.MapFallback("/api/{**rest}", () => Results.NotFound());

// Any other address that is not a file (e.g. /category/shoes, /sale) is a page of the Angular app:
// return index.html, and Angular's router shows the right page. Without this, refreshing
// the browser on /category/shoes would give 404.
app.MapFallbackToFile("index.html");

app.Run();

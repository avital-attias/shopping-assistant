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
builder.Services.AddHttpClient<AiServiceClient>(client =>
{
    client.BaseAddress = new Uri(aiServiceUrl.TrimEnd('/') + "/");
    // Longer than the AI service needs in the worst case (Gemini retries), shorter than "forever"
    client.Timeout = TimeSpan.FromSeconds(90);
});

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

app.MapControllers();

app.Run();

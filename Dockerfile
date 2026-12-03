# The website as one container image: the Angular site + the .NET API in a single service.
# The .NET API serves the site's files too, so the cloud gives one link for everything.
# It is built in three stages; only the last one becomes the image that runs.
# Build locally (needs Docker), from the repository root:  docker build -t shop-site .

# ---------- Stage 1: build the Angular site into static files (HTML, JS, CSS, images) ----------
FROM node:24-slim AS frontend
WORKDIR /src/frontend

# Packages first (cached while package*.json don't change), then the code
COPY frontend/package.json frontend/package-lock.json ./
RUN npm ci
COPY frontend/ ./
# Production build → dist/frontend/browser (uses environment.ts: apiUrl = '/api', the same server)
RUN npm run build

# ---------- Stage 2: build and publish the .NET API (like Publish in Visual Studio) ----------
FROM mcr.microsoft.com/dotnet/sdk:10.0 AS backend
WORKDIR /src

# NuGet packages first (cached while the .csproj doesn't change), then the code
COPY backend/ShopApi/ShopApi.csproj ShopApi/
RUN dotnet restore ShopApi/ShopApi.csproj
COPY backend/ShopApi/ ShopApi/
RUN dotnet publish ShopApi/ShopApi.csproj -c Release -o /app/publish --no-restore

# ---------- Stage 3: the image that runs — only the .NET runtime, no SDK and no Node ----------
FROM mcr.microsoft.com/dotnet/aspnet:10.0
WORKDIR /app

# The published API, and the Angular files in wwwroot (the folder ASP.NET Core serves files from)
COPY --from=backend /app/publish ./
COPY --from=frontend /src/frontend/dist/frontend/browser ./wwwroot

# Cloud Run sends requests to port 8080
ENV ASPNETCORE_HTTP_PORTS=8080

# Run as the image's regular (non-root) user
USER $APP_UID

ENTRYPOINT ["dotnet", "ShopApi.dll"]

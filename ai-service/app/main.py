"""
The AI service:
Run it with:  .venv\\Scripts\\uvicorn app.main:app --port 8000
"""

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

import httpx
from fastapi import FastAPI

from app.config import settings
from app.dotnet_tools import DotnetToolsClient


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    """Runs once when the service starts (before "yield") and once when it stops (after "yield")."""
    # One HTTP client for the whole service: it keeps connections to .NET open and reuses them.
    # base_url: every request path is added to it ("/tools/x" → http://localhost:5280/api/tools/x).
    async with httpx.AsyncClient(base_url=settings.dotnet_api_url, timeout=10.0) as http:
        app.state.http = http
        app.state.dotnet_tools = DotnetToolsClient(http)
        yield  # ← the service runs here, handling requests
    # Leaving "async with" closes the HTTP client and its connections.


# The web application object (like "var app = builder.Build();")
app = FastAPI(title="Shopping Assistant AI Service", lifespan=lifespan)


# GET /health — is the service up, and can it reach the .NET API?
@app.get("/health")
async def health() -> dict[str, str]:
    try:
        response = await app.state.http.get("/health")
        dotnet_status = "reachable" if response.is_success else f"error {response.status_code}"
    except httpx.HTTPError:
        dotnet_status = "unreachable"

    return {"status": "healthy", "dotnetApiUrl": settings.dotnet_api_url, "dotnetApi": dotnet_status}

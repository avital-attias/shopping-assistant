"""
The AI service — entry point (like Program.cs in .NET).
Run it with:  .venv\\Scripts\\uvicorn app.main:app --port 8000
"""

from fastapi import FastAPI

from app.config import settings

# The web application object (like "var app = builder.Build();")
app = FastAPI(title="Shopping Assistant AI Service")


# GET /health — is the service up, and which .NET API is it configured to use?
@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "healthy", "dotnetApiUrl": settings.dotnet_api_url}

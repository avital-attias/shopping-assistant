"""
The AI service — entry point (like Program.cs in .NET).
Run it with:  .venv\\Scripts\\uvicorn app.main:app --port 8000
"""

from fastapi import FastAPI

# The web application object (like "var app = builder.Build();")
app = FastAPI(title="Shopping Assistant AI Service")


# GET /health — is the service up?
@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "healthy"}

"""
The AI service:
Run it with:  .venv\\Scripts\\uvicorn app.main:app --port 8000
"""

import logging
import ssl
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

import httpx
from fastapi import FastAPI, HTTPException, Request
from google import genai
from google.genai import errors as genai_errors
from google.genai import types

from app.assistant import AssistantBusyError, ShoppingAssistant
from app.chat_models import ChatRequest, ChatResponse
from app.config import settings
from app.dotnet_tools import DotnetToolsClient

BUSY_MESSAGE = "העוזר עמוס כרגע, נסו שוב בעוד רגע."
DOTNET_DOWN_MESSAGE = "לא ניתן לגשת כרגע לנתוני החנות, נסו שוב בעוד רגע."
AI_FAILED_MESSAGE = "לא הצלחנו לעבד את הבקשה, נסו לנסח אותה מחדש."

# Writes to the service's log (like ILogger<T> in .NET)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    """Runs once when the service starts (before "yield") and once when it stops (after "yield")."""
    # One HTTP client for the whole service: it keeps connections to .NET open and reuses them.
    # base_url: every request path is added to it ("/tools/x" → http://localhost:5280/api/tools/x).
    async with httpx.AsyncClient(base_url=settings.dotnet_api_url, timeout=10.0) as http:
        app.state.http = http
        app.state.dotnet_tools = DotnetToolsClient(http)

        # One Gemini client for the whole service too (like a Singleton). The key is read only here.
        # timeout (in milliseconds): without it a call to a busy model can hang for minutes.
        # Google answers a call that ran out of time with 504, which the assistant retries.
        # verify: trust the certificates the operating system trusts (on Windows, its certificate store).
        # Without it, a machine whose antivirus or network filter inspects HTTPS fails with
        # CERTIFICATE_VERIFY_FAILED; in the cloud the system certificates are used as usual.
        gemini = genai.Client(
            api_key=settings.gemini_api_key.get_secret_value(),
            http_options=types.HttpOptions(
                timeout=20_000,
                async_client_args={"verify": ssl.create_default_context()},
            ),
        )
        app.state.assistant = ShoppingAssistant(gemini, settings.gemini_model, app.state.dotnet_tools)

        yield  # ← the service runs here, handling requests

        await gemini.aio.aclose()  # close Gemini's connections when the service stops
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


# POST /chat — the whole conversation in, the assistant's reply + recommended products out.
# FastAPI validates the body against ChatRequest first (422 if invalid), like [ApiController] in .NET.
# response_model_by_alias: the JSON uses the camelCase names (recommendedProducts).
@app.post("/chat", response_model=ChatResponse, response_model_by_alias=True)
async def chat(body: ChatRequest, request: Request) -> ChatResponse:
    assistant: ShoppingAssistant = request.app.state.assistant
    messages = [message.model_dump() for message in body.messages]  # Pydantic objects → plain dicts

    try:
        reply = await assistant.answer(messages)
    except AssistantBusyError:
        # 503 = Service Unavailable: Gemini is busy even after retrying
        raise HTTPException(status_code=503, detail=BUSY_MESSAGE)
    except httpx.HTTPError:
        # .NET is down or failing (any error the tool executor did not turn into a message for the model)
        raise HTTPException(status_code=502, detail=DOTNET_DOWN_MESSAGE)
    except genai_errors.APIError as error:
        # Any other answer from Gemini's side (e.g. a network filter blocked the request, or a bad request):
        # log it for us, and give the customer an orderly message instead of a 500 crash.
        logger.error("Gemini request failed: %s %s", error.code, error.status)
        raise HTTPException(status_code=502, detail=AI_FAILED_MESSAGE)
    except Exception:
        # Anything unexpected (e.g. Gemini cannot be reached: a network or certificate error).
        # logger.exception writes the full error to the log; the customer gets a Hebrew message, not a 500.
        logger.exception("Chat request failed")
        raise HTTPException(status_code=502, detail=AI_FAILED_MESSAGE)

    return ChatResponse(reply=reply.text, recommended_products=reply.recommended_products)

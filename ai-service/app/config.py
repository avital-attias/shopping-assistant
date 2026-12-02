"""
Settings of the AI service (like appsettings.json + IConfiguration in .NET).

Where a value comes from, highest priority first:
  1. an environment variable   (e.g. DOTNET_API_URL=...)  ← used in the cloud
  2. the .env file             (local development, never committed)
  3. the default written below
"""

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    # Where the .NET API lives. Its /api/tools/... endpoints are the assistant's tools.
    dotnet_api_url: str = "http://localhost:5280/api"

    # Google AI Studio API key (GEMINI_API_KEY). No default — the service will not start without it.
    # SecretStr hides the value when printed or logged: it shows "**********" instead of the key.
    gemini_api_key: SecretStr

    # Which Gemini model answers the customers (GEMINI_MODEL) — changeable without touching code.
    # A fixed version (not "latest"), so the assistant's behavior doesn't change behind our back.
    # flash-lite: answers in a few seconds; the bigger Flash models were often overloaded (503/504) in testing.
    gemini_model: str = "gemini-3.5-flash-lite"

    # How to load the values: also read the .env file (if it exists).
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")


# One shared instance for the whole service (like a Singleton in DI)
settings = Settings()

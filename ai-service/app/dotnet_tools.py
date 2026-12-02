"""
Client for the .NET tool endpoints (/api/tools/...).
The .NET API owns the database; this service only asks it questions.
"""

from typing import Any

import httpx


class DotnetToolsClient:
    """Calls the assistant's tools that are implemented in the .NET API."""

    def __init__(self, http: httpx.AsyncClient) -> None:
        # The HTTP client is created once for the whole service and passed in
        # (dependency injection — like an HttpClient from IHttpClientFactory in .NET).
        self._http = http

    async def get_catalog_options(self) -> dict[str, Any]:
        """GET /api/tools/catalog-options — what the store sells (categories, sizes, colors…)."""
        response = await self._http.get("/tools/catalog-options")
        response.raise_for_status()  # throws an exception on 4xx / 5xx
        return response.json()

    async def search_products(self, filters: dict[str, Any]) -> dict[str, Any]:
        """POST /api/tools/search-products — in-stock products matching the filters."""
        # Send only the filters that have a value (None = "not given")
        body = {name: value for name, value in filters.items() if value is not None}
        response = await self._http.post("/tools/search-products", json=body)
        response.raise_for_status()
        return response.json()

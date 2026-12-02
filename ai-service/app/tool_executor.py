"""
Runs the tools that Gemini asks for.

Gemini only answers "please run search_products with {...}". This class actually runs it:
  - get_catalog_options / search_products → .NET, through DotnetToolsClient
  - recommend_products                    → here, after checking the ids

One ToolExecutor is created for every chat request, so what it remembers
(the ids that were found, the recommended ids) belongs to that request only.
"""

from typing import Any

import httpx

from app.dotnet_tools import DotnetToolsClient

# Same limit as in the recommend_products declaration
MAX_RECOMMENDATIONS = 5


class ToolExecutor:
    def __init__(self, dotnet_tools: DotnetToolsClient) -> None:
        self._dotnet_tools = dotnet_tools
        # Every product that search_products returned in this request, by id (like Dictionary<int, ...>).
        # Only these ids may be recommended — the model cannot invent products.
        self._found_products: dict[int, dict[str, Any]] = {}
        # The accepted recommendations, read by the chat endpoint at the end
        self.recommended_ids: list[int] = []

    async def run(self, name: str, args: dict[str, Any] | None) -> dict[str, Any]:
        """Runs one tool and returns its result as a dict (that is what Gemini gets back)."""
        args = args or {}  # a tool without parameters may arrive with args = None
        try:
            if name == "get_catalog_options":
                return await self._dotnet_tools.get_catalog_options()
            if name == "search_products":
                return await self._search_products(args)
            if name == "recommend_products":
                return self._recommend_products(args)
            return {"error": f"Unknown tool: {name}"}
        except httpx.HTTPStatusError as error:
            # 400 = the model sent invalid filters (e.g. a negative price).
            # Tell the model what was wrong, so it can fix the call — don't crash the chat.
            if error.response.status_code == 400:
                return {"error": "Invalid search filters", "details": error.response.text}
            raise  # any other error (.NET is broken) is a real failure

    async def _search_products(self, args: dict[str, Any]) -> dict[str, Any]:
        filters = dict(args)  # a copy, so the caller's dict is not changed
        # Gemini sends every number as a float (10.0); .NET's int Limit rejects "10.0"
        if "limit" in filters:
            filters["limit"] = int(filters["limit"])

        result = await self._dotnet_tools.search_products(filters)

        # Remember the products that really exist in the store and are in stock
        for match in result["matches"]:
            self._found_products[match["id"]] = match
        return result

    @property
    def recommended_products(self) -> list[dict[str, Any]]:
        """The full details (from .NET) of the recommended products, in the recommended order."""
        return [self._found_products[product_id] for product_id in self.recommended_ids]

    def _recommend_products(self, args: dict[str, Any]) -> dict[str, Any]:
        requested = [int(product_id) for product_id in args.get("productIds", [])]

        # dict.fromkeys removes duplicates and keeps the order (like .Distinct() in LINQ)
        unique = list(dict.fromkeys(requested))
        accepted = [product_id for product_id in unique if product_id in self._found_products][:MAX_RECOMMENDATIONS]
        rejected = [product_id for product_id in unique if product_id not in self._found_products]

        if not accepted:
            return {
                "error": "None of these ids were returned by search_products. "
                         "Search first, then recommend only ids from the results.",
                "rejectedIds": rejected,
            }

        self.recommended_ids = accepted
        result: dict[str, Any] = {"recommendedIds": accepted}
        if rejected:
            result["rejectedIds"] = rejected
            result["note"] = "These ids were not in the search results and were ignored."
        return result

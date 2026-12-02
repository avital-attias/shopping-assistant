"""
Unit tests for ToolExecutor — no real .NET server and no Gemini.

FakeDotnetTools stands in for DotnetToolsClient (like a hand-written stub in C# tests):
it returns ready-made answers and records what it was asked.
"""

import asyncio

import httpx

from app.tool_executor import ToolExecutor


class FakeDotnetTools:
    def __init__(self, matches=None, status_code=200):
        self.matches = matches or []
        self.status_code = status_code
        self.sent_filters = None

    async def get_catalog_options(self):
        return {"categories": [], "colors": ["לבן"]}

    async def search_products(self, filters):
        self.sent_filters = filters
        if self.status_code != 200:
            request = httpx.Request("POST", "http://dotnet.test/api/tools/search-products")
            response = httpx.Response(self.status_code, text="maxPrice must be >= 0", request=request)
            raise httpx.HTTPStatusError("error", request=request, response=response)
        return {"totalMatches": len(self.matches), "matches": self.matches, "nearMisses": None}


def products(*ids):
    return [{"id": product_id, "name": f"product {product_id}"} for product_id in ids]


def test_get_catalog_options_goes_to_dotnet():
    executor = ToolExecutor(FakeDotnetTools())
    result = asyncio.run(executor.run("get_catalog_options", None))  # None args are allowed
    assert result["colors"] == ["לבן"]


def test_search_products_sends_the_filters_and_turns_limit_into_an_int():
    fake = FakeDotnetTools(matches=products(1, 2))
    executor = ToolExecutor(fake)

    result = asyncio.run(executor.run("search_products", {"size": "38", "maxPrice": 300.0, "limit": 5.0}))

    assert fake.sent_filters == {"size": "38", "maxPrice": 300.0, "limit": 5}
    assert isinstance(fake.sent_filters["limit"], int)
    assert result["totalMatches"] == 2


def test_invalid_filters_return_an_error_to_the_model_instead_of_crashing():
    executor = ToolExecutor(FakeDotnetTools(status_code=400))
    result = asyncio.run(executor.run("search_products", {"maxPrice": -5}))
    assert result["error"] == "Invalid search filters"
    assert "maxPrice" in result["details"]


def test_a_server_error_from_dotnet_is_raised():
    executor = ToolExecutor(FakeDotnetTools(status_code=500))
    try:
        asyncio.run(executor.run("search_products", {}))
        raise AssertionError("expected an HTTPStatusError")
    except httpx.HTTPStatusError as error:
        assert error.response.status_code == 500


def test_recommend_accepts_only_ids_that_were_found():
    executor = ToolExecutor(FakeDotnetTools(matches=products(1, 2)))

    async def conversation():
        await executor.run("search_products", {"size": "38"})
        return await executor.run("recommend_products", {"productIds": [2, 99, 1, 2]})

    result = asyncio.run(conversation())

    assert result["recommendedIds"] == [2, 1]   # order kept, duplicate removed
    assert result["rejectedIds"] == [99]        # 99 was never found → invented
    assert executor.recommended_ids == [2, 1]
    # The details come from the search results (.NET), in the recommended order
    assert [product["name"] for product in executor.recommended_products] == ["product 2", "product 1"]


def test_recommend_before_any_search_is_rejected():
    executor = ToolExecutor(FakeDotnetTools())
    result = asyncio.run(executor.run("recommend_products", {"productIds": [1]}))
    assert "error" in result
    assert executor.recommended_ids == []


def test_recommend_keeps_at_most_five():
    executor = ToolExecutor(FakeDotnetTools(matches=products(1, 2, 3, 4, 5, 6, 7)))

    async def conversation():
        await executor.run("search_products", {})
        return await executor.run("recommend_products", {"productIds": [1, 2, 3, 4, 5, 6, 7]})

    assert asyncio.run(conversation())["recommendedIds"] == [1, 2, 3, 4, 5]


def test_an_unknown_tool_returns_an_error():
    executor = ToolExecutor(FakeDotnetTools())
    result = asyncio.run(executor.run("delete_everything", {}))
    assert result == {"error": "Unknown tool: delete_everything"}

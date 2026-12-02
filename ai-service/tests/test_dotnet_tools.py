"""
Unit tests for DotnetToolsClient — no real .NET server needed.

httpx.MockTransport is a fake network: every request goes to the function we give it,
which records the request and returns a ready-made answer
(like a mocked HttpMessageHandler in .NET tests).
"""

import asyncio
import json

import httpx

from app.dotnet_tools import DotnetToolsClient

BASE_URL = "http://dotnet.test/api"


def make_client(handler) -> tuple[DotnetToolsClient, httpx.AsyncClient]:
    http = httpx.AsyncClient(base_url=BASE_URL, transport=httpx.MockTransport(handler))
    return DotnetToolsClient(http), http


def test_search_products_posts_only_the_filters_that_have_a_value():
    sent = {}  # what the fake server received

    def handler(request: httpx.Request) -> httpx.Response:
        sent["method"] = request.method
        sent["url"] = str(request.url)
        sent["body"] = json.loads(request.content)
        return httpx.Response(200, json={"totalMatches": 0, "matches": [], "nearMisses": []})

    async def run():
        tools, http = make_client(handler)
        async with http:
            return await tools.search_products({"size": "38", "maxPrice": 300, "color": None})

    result = asyncio.run(run())  # runs the async code and waits for it (like .GetAwaiter().GetResult())

    assert sent["method"] == "POST"
    assert sent["url"] == f"{BASE_URL}/tools/search-products"
    assert sent["body"] == {"size": "38", "maxPrice": 300}  # "color": None was not sent
    assert result["totalMatches"] == 0


def test_get_catalog_options_returns_the_json():
    def handler(request: httpx.Request) -> httpx.Response:
        assert request.url == f"{BASE_URL}/tools/catalog-options"
        return httpx.Response(200, json={"categories": [], "colors": ["לבן"]})

    async def run():
        tools, http = make_client(handler)
        async with http:
            return await tools.get_catalog_options()

    assert asyncio.run(run())["colors"] == ["לבן"]


def test_an_error_from_dotnet_raises_an_exception():
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(400, json={"title": "One or more validation errors occurred."})

    async def run():
        tools, http = make_client(handler)
        async with http:
            await tools.search_products({"maxPrice": -5})

    try:
        asyncio.run(run())
        raise AssertionError("expected an HTTPStatusError")
    except httpx.HTTPStatusError as error:
        assert error.response.status_code == 400

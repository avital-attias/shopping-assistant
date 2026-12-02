"""
Tests for the tool declarations in app/tools.py.

They protect the contract with .NET: if someone renames a parameter here
(or in SearchProductsRequest), the model would send a field .NET ignores — these tests catch it.
"""

from app.tools import RECOMMEND_PRODUCTS, SEARCH_PRODUCTS, SHOP_TOOLS

# The property names of the .NET SearchProductsRequest record, in camelCase (as they appear in JSON)
DOTNET_SEARCH_FIELDS = {
    "category", "subCategory", "size", "minPrice", "maxPrice",
    "color", "gender", "onSaleOnly", "text", "limit",
}


def test_the_store_has_exactly_three_tools():
    names = [declaration.name for declaration in SHOP_TOOLS.function_declarations]
    assert names == ["get_catalog_options", "search_products", "recommend_products"]


def test_search_products_parameters_match_the_dotnet_request():
    properties = SEARCH_PRODUCTS.parameters_json_schema["properties"]
    assert set(properties) == DOTNET_SEARCH_FIELDS


def test_search_products_has_no_required_filters():
    # Every filter is optional — the customer may ask for anything ("משהו במבצע")
    assert "required" not in SEARCH_PRODUCTS.parameters_json_schema


def test_search_products_limits_match_the_dotnet_validation():
    properties = SEARCH_PRODUCTS.parameters_json_schema["properties"]
    assert (properties["limit"]["minimum"], properties["limit"]["maximum"]) == (1, 20)  # [Range(1, 20)]
    assert properties["text"]["maxLength"] == 50                                         # [MaxLength(50)]


def test_recommend_products_requires_a_list_of_ids():
    schema = RECOMMEND_PRODUCTS.parameters_json_schema
    assert schema["required"] == ["productIds"]
    assert schema["properties"]["productIds"]["items"] == {"type": "integer"}


def test_every_tool_has_a_description():
    # The description is how the model knows when to use the tool
    for declaration in SHOP_TOOLS.function_declarations:
        assert declaration.description, f"{declaration.name} has no description"

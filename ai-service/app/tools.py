"""
The tools the Gemini model may ask us to run (function calling).

These are only DECLARATIONS: a name, a description and the parameters (as JSON Schema).
Gemini reads them to decide when to call a tool and with which arguments
(like an interface with XML docs — the implementation lives elsewhere):
  - get_catalog_options, search_products  → implemented in .NET (/api/tools/...), called via DotnetToolsClient
  - recommend_products                    → implemented here in Python (no database needed)

The descriptions are instructions for the model, so they are written carefully.
"""

from google.genai import types

GET_CATALOG_OPTIONS = types.FunctionDeclaration(
    name="get_catalog_options",
    description=(
        "Returns what the store sells: categories (code, name, sub-categories, sizes), "
        "genders, colors, brands and the price range. "
        "Call it before searching, so the filters use exact values that exist in the store "
        "(for example, the customer writes 'סניקרס' but the sub-category is 'נעלי ספורט')."
    ),
    # No parameters: an empty object
    parameters_json_schema={"type": "object", "properties": {}},
)

SEARCH_PRODUCTS = types.FunctionDeclaration(
    name="search_products",
    description=(
        "Searches products that are in stock, sorted from the cheapest final price. "
        "Every filter is optional; send only the filters the customer asked for. "
        "Use exact values from get_catalog_options. "
        "If nothing matches, the result contains nearMisses: how many products would match "
        "if one filter were removed — use them to suggest alternatives."
    ),
    # The property names are exactly the .NET SearchProductsRequest names (camelCase),
    # so the arguments Gemini sends are passed to .NET as they are.
    parameters_json_schema={
        "type": "object",
        "properties": {
            "category": {
                "type": "string",
                "description": "Category code from get_catalog_options, e.g. 'shoes', 'kids', 'babies'.",
            },
            "subCategory": {
                "type": "string",
                "description": "Exact sub-category name from get_catalog_options, e.g. 'נעלי ספורט'.",
            },
            "size": {
                "type": "string",
                "description": "Exact size label, e.g. '38', '5-6', '6-12M'. Only products with this size in stock are returned.",
            },
            "minPrice": {
                "type": "number",
                "description": "Lowest final price (after sale) in ILS.",
            },
            "maxPrice": {
                "type": "number",
                "description": "Highest final price (after sale) in ILS — the customer's budget.",
            },
            "color": {
                "type": "string",
                "description": "Exact color from get_catalog_options, e.g. 'לבן'.",
            },
            "gender": {
                "type": "string",
                "description": "Exact gender from get_catalog_options, e.g. 'נשים', 'בנות'. Unisex products always match too.",
            },
            "onSaleOnly": {
                "type": "boolean",
                "description": "true = only products that are on sale.",
            },
            "text": {
                "type": "string",
                "description": "Free text searched in the name, description and sub-category. Use only when no exact filter fits.",
                "maxLength": 50,
            },
            "limit": {
                "type": "integer",
                "description": "How many products to return (1-20). Default 10.",
                "minimum": 1,
                "maximum": 20,
            },
        },
    },
)

RECOMMEND_PRODUCTS = types.FunctionDeclaration(
    name="recommend_products",
    description=(
        "Marks the products you recommend to the customer; they are highlighted in the store page. "
        "Call it once, before your final answer, with the ids of the best matches (up to 5). "
        "Use only ids that were returned by search_products in this conversation."
    ),
    parameters_json_schema={
        "type": "object",
        "properties": {
            "productIds": {
                "type": "array",
                "items": {"type": "integer"},
                "description": "Ids of the recommended products, best match first.",
                "minItems": 1,
                "maxItems": 5,
            },
        },
        "required": ["productIds"],
    },
)

# All the declarations together, in the form Gemini's config expects:
#   types.GenerateContentConfig(tools=[SHOP_TOOLS], ...)
SHOP_TOOLS = types.Tool(
    function_declarations=[GET_CATALOG_OPTIONS, SEARCH_PRODUCTS, RECOMMEND_PRODUCTS],
)

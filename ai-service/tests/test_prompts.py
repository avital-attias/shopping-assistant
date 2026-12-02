"""
Tests for the system prompt in app/prompts.py.

The prompt mentions the tools by name. If a tool is renamed in app/tools.py
and not here, the model would be told to call a tool that does not exist — this test catches it.
"""

from app.prompts import SYSTEM_PROMPT
from app.tools import SHOP_TOOLS


def test_the_prompt_mentions_every_tool_by_its_exact_name():
    for declaration in SHOP_TOOLS.function_declarations:
        assert declaration.name in SYSTEM_PROMPT, f"the prompt does not mention {declaration.name}"


def test_the_prompt_forbids_inventing_products():
    assert "לעולם אל תמציא" in SYSTEM_PROMPT


def test_the_prompt_tells_the_model_to_use_near_misses():
    assert "nearMisses" in SYSTEM_PROMPT  # the exact JSON field name from .NET

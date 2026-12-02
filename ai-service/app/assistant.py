"""
The shopping assistant: the conversation loop between Gemini and our tools.

Gemini remembers nothing between calls, so every call gets the whole conversation.
The loop (manual function calling — the SDK's automatic mode is turned off, so every step is visible):
  1. send the conversation to Gemini
  2. Gemini asked for tools?  → run them, add its request + our results to the conversation, go to 1
  3. Gemini answered with text → that is the final answer
"""

import asyncio
from dataclasses import dataclass
from typing import Any

from google import genai
from google.genai import errors, types

from app.dotnet_tools import DotnetToolsClient
from app.prompts import SYSTEM_PROMPT
from app.tool_executor import ToolExecutor
from app.tools import SHOP_TOOLS

# Safety limit: a normal question needs 3-4 rounds (catalog → search → recommend → answer).
# If the model keeps asking for tools, we stop instead of looping (and paying) forever.
MAX_TOOL_ROUNDS = 6

# Gemini errors worth trying again: 429 = too many requests, 500/503/504 = Google is busy or failing
RETRYABLE_STATUS_CODES = {429, 500, 503, 504}
MAX_ATTEMPTS = 3

TOO_MANY_ROUNDS_REPLY = "סליחה, לא הצלחתי להשלים את החיפוש. אפשר לנסח את הבקשה שוב, אולי בקצרה יותר?"
EMPTY_REPLY = "סליחה, לא הצלחתי לנסח תשובה. אפשר לנסות שוב?"


class AssistantBusyError(Exception):
    """Gemini is overloaded even after retrying. The endpoint turns this into a friendly message."""


@dataclass
class AssistantReply:
    """What the assistant returns (like a C# record): the text and the recommended products."""
    text: str
    recommended_products: list[dict[str, Any]]


def to_gemini_content(message: dict[str, str]) -> types.Content:
    """One chat message from the UI → Gemini's format. Gemini calls the assistant 'model'."""
    role = "model" if message["role"] == "assistant" else "user"
    return types.Content(role=role, parts=[types.Part(text=message["text"])])


class ShoppingAssistant:
    def __init__(
        self,
        gemini: genai.Client,
        model: str,
        dotnet_tools: DotnetToolsClient,
        retry_delay_seconds: float = 1.0,
    ) -> None:
        self._gemini = gemini
        self._model = model
        self._dotnet_tools = dotnet_tools
        self._retry_delay_seconds = retry_delay_seconds  # tests pass 0, so they don't wait
        # The same settings for every call
        self._config = types.GenerateContentConfig(
            system_instruction=SYSTEM_PROMPT,
            tools=[SHOP_TOOLS],
            # We run the tools ourselves (the loop below), not the SDK
            automatic_function_calling=types.AutomaticFunctionCallingConfig(disable=True),
        )

    async def answer(self, messages: list[dict[str, str]]) -> AssistantReply:
        """messages = the whole conversation so far: [{"role": "user"|"assistant", "text": "..."}, ...]"""
        executor = ToolExecutor(self._dotnet_tools)  # a new one per request: its memory is this chat's only
        contents = [to_gemini_content(message) for message in messages]

        for _ in range(MAX_TOOL_ROUNDS):  # "_" = the loop counter is not used
            response = await self._generate(contents)

            calls = response.function_calls  # the tools Gemini asked for (None if it answered with text)
            if not calls:
                text = (response.text or "").strip()
                return AssistantReply(text=text or EMPTY_REPLY, recommended_products=executor.recommended_products)

            # Keep Gemini's request in the conversation, exactly as it was sent
            contents.append(response.candidates[0].content)

            # Run every requested tool and send all the results back in one message
            result_parts = []
            for call in calls:
                result = await executor.run(call.name, call.args)
                result_parts.append(types.Part.from_function_response(name=call.name, response=result))
            contents.append(types.Content(role="user", parts=result_parts))

        return AssistantReply(text=TOO_MANY_ROUNDS_REPLY, recommended_products=executor.recommended_products)

    async def _generate(self, contents: list[types.Content]) -> types.GenerateContentResponse:
        """One call to Gemini, retried when Google is busy (wait 1s, then 2s)."""
        for attempt in range(1, MAX_ATTEMPTS + 1):
            try:
                return await self._gemini.aio.models.generate_content(
                    model=self._model, contents=contents, config=self._config,
                )
            except errors.APIError as error:
                if error.code not in RETRYABLE_STATUS_CODES:
                    raise  # e.g. 400 / 403 — trying again would not help
                if attempt == MAX_ATTEMPTS:
                    raise AssistantBusyError() from error  # "from" keeps the original error (like InnerException)
                await asyncio.sleep(self._retry_delay_seconds * attempt)
        raise AssertionError("unreachable")

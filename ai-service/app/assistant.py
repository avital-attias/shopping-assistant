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

# Gemini usually answers in about 1-2 seconds, but now and then a request gets stuck for 10-20 seconds.
# If no answer arrived after this long, we send the same request again and take whichever answers first.
HEDGE_AFTER_SECONDS = 3.0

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
        hedge_after_seconds: float = HEDGE_AFTER_SECONDS,
    ) -> None:
        self._gemini = gemini
        self._model = model
        self._dotnet_tools = dotnet_tools
        self._retry_delay_seconds = retry_delay_seconds  # tests pass 0, so they don't wait
        self._hedge_after_seconds = hedge_after_seconds  # tests pass a tiny value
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
                return await self._generate_hedged(contents)
            except errors.APIError as error:
                if error.code not in RETRYABLE_STATUS_CODES:
                    raise  # e.g. 400 / 403 — trying again would not help
                if attempt == MAX_ATTEMPTS:
                    raise AssistantBusyError() from error  # "from" keeps the original error (like InnerException)
                await asyncio.sleep(self._retry_delay_seconds * attempt)
        raise AssertionError("unreachable")

    async def _generate_hedged(self, contents: list[types.Content]) -> types.GenerateContentResponse:
        """
        One call to Gemini with a backup request (a "hedged request"):
        if there is no answer after HEDGE_AFTER_SECONDS, the same request is sent again,
        the first answer that arrives wins, and the other request is cancelled.
        """
        # create_task starts the call in the background right away (like Task.Run in C#)
        tasks = [asyncio.create_task(self._call_gemini(contents))]
        try:
            # Wait for the first request, but at most HEDGE_AFTER_SECONDS (it keeps running after that)
            done, _ = await asyncio.wait(tasks, timeout=self._hedge_after_seconds)
            if not done:
                tasks.append(asyncio.create_task(self._call_gemini(contents)))  # the backup request

            # as_completed gives the requests in the order they finish (like Task.WhenAny in a loop).
            # The first success is returned; if one fails, we still wait for the other.
            last_error: Exception | None = None
            for finished in asyncio.as_completed(tasks):
                try:
                    return await finished
                except Exception as error:
                    last_error = error
            raise last_error  # both failed: the retry loop in _generate decides what to do
        finally:
            # Runs on every way out (like finally in C#): stop the request that is still running,
            # so it does not keep a connection open. cancel() does nothing to a task that already finished.
            for task in tasks:
                task.cancel()

    async def _call_gemini(self, contents: list[types.Content]) -> types.GenerateContentResponse:
        """A single request to Gemini."""
        return await self._gemini.aio.models.generate_content(
            model=self._model, contents=contents, config=self._config,
        )

"""
Unit tests for ShoppingAssistant — no real Gemini and no real .NET.

FakeGemini plays a script: every call returns the next ready-made response
(first "please run search_products", then a text answer...), and records what it was sent.
It has the same shape as genai.Client: fake.aio.models.generate_content(...).
"""

import asyncio
from types import SimpleNamespace

from google.genai import errors, types

from app.assistant import (
    MAX_TOOL_ROUNDS,
    TOO_MANY_ROUNDS_REPLY,
    AssistantBusyError,
    ShoppingAssistant,
)


class FakeGemini:
    def __init__(self, script):
        self.script = list(script)  # responses (or errors to raise), in order
        self.calls = []             # the contents sent in every call
        # SimpleNamespace builds the nested shape client.aio.models.generate_content
        self.aio = SimpleNamespace(models=SimpleNamespace(generate_content=self._generate_content))

    async def _generate_content(self, model, contents, config):
        self.calls.append(list(contents))  # a copy: the assistant keeps appending to its list
        step = self.script.pop(0)
        if isinstance(step, Slow):
            await asyncio.sleep(step.seconds)  # a request that is "stuck" for a while
            step = step.step
        if isinstance(step, Exception):
            raise step
        return step


class Slow:
    """A script step that answers only after some seconds (a request stuck at Google)."""
    def __init__(self, seconds, step):
        self.seconds = seconds
        self.step = step


class FakeDotnetTools:
    def __init__(self, matches):
        self.matches = matches

    async def get_catalog_options(self):
        return {"categories": []}

    async def search_products(self, filters):
        return {"totalMatches": len(self.matches), "matches": self.matches, "nearMisses": None}


def tool_call(name, args=None):
    """A Gemini response that asks to run one tool."""
    part = types.Part(function_call=types.FunctionCall(name=name, args=args or {}))
    return types.GenerateContentResponse(candidates=[types.Candidate(content=types.Content(role="model", parts=[part]))])


def text_answer(text):
    """A Gemini response with a final text answer."""
    part = types.Part(text=text)
    return types.GenerateContentResponse(candidates=[types.Candidate(content=types.Content(role="model", parts=[part]))])


def busy_error():
    return errors.ServerError(503, {"error": {"code": 503, "message": "busy", "status": "UNAVAILABLE"}})


SHOES = [{"id": 1, "name": "נעלי ריצה", "finalPrice": 249.9}, {"id": 2, "name": "סניקרס", "finalPrice": 199.9}]
QUESTION = [{"role": "user", "text": "נעלי ספורט מידה 38 עד 300"}]


def make_assistant(script, matches=SHOES):
    gemini = FakeGemini(script)
    assistant = ShoppingAssistant(
        gemini, "test-model", FakeDotnetTools(matches), retry_delay_seconds=0, hedge_after_seconds=0.05,
    )
    return assistant, gemini


def test_a_text_answer_without_tools_is_returned_as_is():
    assistant, gemini = make_assistant([text_answer("שלום! במה אפשר לעזור?")])
    reply = asyncio.run(assistant.answer([{"role": "user", "text": "שלום"}]))
    assert reply.text == "שלום! במה אפשר לעזור?"
    assert reply.recommended_products == []
    assert len(gemini.calls) == 1


def test_the_full_loop_search_then_recommend_then_answer():
    assistant, gemini = make_assistant([
        tool_call("search_products", {"size": "38", "maxPrice": 300}),
        tool_call("recommend_products", {"productIds": [2, 1]}),
        text_answer("מצאתי 2 זוגות מתאימים"),
    ])

    reply = asyncio.run(assistant.answer(QUESTION))

    assert reply.text == "מצאתי 2 זוגות מתאימים"
    assert [product["id"] for product in reply.recommended_products] == [2, 1]
    assert len(gemini.calls) == 3
    # The last call carried the whole conversation: question, search request + result, recommend request + result
    last_call = gemini.calls[-1]
    assert [content.role for content in last_call] == ["user", "model", "user", "model", "user"]
    assert last_call[2].parts[0].function_response.name == "search_products"


def test_the_history_roles_are_converted_for_gemini():
    assistant, gemini = make_assistant([text_answer("38")])
    asyncio.run(assistant.answer([
        {"role": "user", "text": "נעלי ספורט"},
        {"role": "assistant", "text": "באיזו מידה?"},
        {"role": "user", "text": "38"},
    ]))
    assert [content.role for content in gemini.calls[0]] == ["user", "model", "user"]


def test_an_invented_id_is_not_recommended():
    assistant, _ = make_assistant([
        tool_call("search_products", {}),
        tool_call("recommend_products", {"productIds": [1, 77]}),
        text_answer("ממליץ על נעלי ריצה"),
    ])
    reply = asyncio.run(assistant.answer(QUESTION))
    assert [product["id"] for product in reply.recommended_products] == [1]


def test_the_loop_stops_after_max_rounds():
    assistant, gemini = make_assistant([tool_call("get_catalog_options")] * MAX_TOOL_ROUNDS)
    reply = asyncio.run(assistant.answer(QUESTION))
    assert reply.text == TOO_MANY_ROUNDS_REPLY
    assert len(gemini.calls) == MAX_TOOL_ROUNDS


def test_a_busy_gemini_is_retried():
    assistant, gemini = make_assistant([busy_error(), text_answer("הנה תשובה")])
    reply = asyncio.run(assistant.answer(QUESTION))
    assert reply.text == "הנה תשובה"
    assert len(gemini.calls) == 2


def test_a_gemini_that_stays_busy_raises_assistant_busy_error():
    assistant, gemini = make_assistant([busy_error(), busy_error(), busy_error()])
    try:
        asyncio.run(assistant.answer(QUESTION))
        raise AssertionError("expected AssistantBusyError")
    except AssistantBusyError:
        assert len(gemini.calls) == 3


def test_a_non_retryable_error_is_raised_at_once():
    bad_request = errors.ClientError(400, {"error": {"code": 400, "message": "bad", "status": "INVALID_ARGUMENT"}})
    assistant, gemini = make_assistant([bad_request])
    try:
        asyncio.run(assistant.answer(QUESTION))
        raise AssertionError("expected ClientError")
    except errors.ClientError:
        assert len(gemini.calls) == 1


def test_a_stuck_request_gets_a_backup_and_the_faster_answer_wins():
    # The first request is stuck for 5 seconds; after 0.05s a backup request is sent and answers at once
    assistant, gemini = make_assistant([Slow(5, text_answer("תשובה איטית")), text_answer("תשובה מהירה")])

    async def timed_answer():
        loop = asyncio.get_running_loop()
        start = loop.time()
        reply = await assistant.answer(QUESTION)
        return reply, loop.time() - start

    reply, seconds = asyncio.run(timed_answer())
    assert reply.text == "תשובה מהירה"
    assert len(gemini.calls) == 2
    assert seconds < 1  # we did not wait for the stuck request (it was cancelled)


def test_a_fast_answer_sends_no_backup_request():
    assistant, gemini = make_assistant([text_answer("מהר")])
    asyncio.run(assistant.answer(QUESTION))
    assert len(gemini.calls) == 1


def test_if_the_backup_fails_the_first_request_can_still_win():
    # Backup request fails at once (busy), the original answers a moment later
    assistant, gemini = make_assistant([Slow(0.2, text_answer("הראשונה הצליחה")), busy_error()])
    reply = asyncio.run(assistant.answer(QUESTION))
    assert reply.text == "הראשונה הצליחה"
    assert len(gemini.calls) == 2

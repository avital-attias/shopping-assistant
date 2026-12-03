"""
Tests for POST /chat — no real Gemini and no real .NET.

TestClient sends real HTTP requests to the FastAPI app in memory (like WebApplicationFactory in .NET).
It is used WITHOUT "with", so the lifespan does not run: no Gemini client and no .NET connection
are created, and each test puts its own fake assistant in app.state.
"""

import httpx
from fastapi.testclient import TestClient

from app.assistant import AssistantBusyError, AssistantReply
from google.genai import errors

from app.main import AI_FAILED_MESSAGE, BUSY_MESSAGE, DOTNET_DOWN_MESSAGE, app

client = TestClient(app)

QUESTION = {"messages": [{"role": "user", "text": "נעלי ספורט מידה 38 עד 300"}]}


class FakeAssistant:
    def __init__(self, reply=None, error=None):
        self.reply = reply
        self.error = error
        self.received = None

    async def answer(self, messages):
        self.received = messages
        if self.error:
            raise self.error
        return self.reply


def use_assistant(fake):
    app.state.assistant = fake
    return fake


def test_chat_returns_the_reply_and_the_products_in_camel_case():
    fake = use_assistant(FakeAssistant(AssistantReply(
        text="מצאתי 2 זוגות", recommended_products=[{"id": 1, "name": "נעלי ריצה", "finalPrice": 249.9}],
    )))

    response = client.post("/chat", json=QUESTION)

    assert response.status_code == 200
    assert response.json() == {
        "reply": "מצאתי 2 זוגות",
        "recommendedProducts": [{"id": 1, "name": "נעלי ריצה", "finalPrice": 249.9}],
    }
    assert fake.received == [{"role": "user", "text": "נעלי ספורט מידה 38 עד 300"}]


def test_a_busy_gemini_returns_503_with_a_hebrew_message():
    use_assistant(FakeAssistant(error=AssistantBusyError()))
    response = client.post("/chat", json=QUESTION)
    assert response.status_code == 503
    assert response.json()["detail"] == BUSY_MESSAGE


def test_a_dotnet_failure_returns_502():
    use_assistant(FakeAssistant(error=httpx.ConnectError("connection refused")))
    response = client.post("/chat", json=QUESTION)
    assert response.status_code == 502
    assert response.json()["detail"] == DOTNET_DOWN_MESSAGE


def test_any_other_gemini_error_returns_502_instead_of_crashing():
    # e.g. a network filter answers 418 instead of Google
    blocked = errors.ClientError(418, {"error": {"code": 418, "message": "blocked", "status": "BLOCKED"}})
    use_assistant(FakeAssistant(error=blocked))
    response = client.post("/chat", json=QUESTION)
    assert response.status_code == 502
    assert response.json()["detail"] == AI_FAILED_MESSAGE


def test_an_unexpected_error_returns_502_instead_of_crashing():
    # e.g. Gemini cannot be reached because of a certificate error on this machine
    use_assistant(FakeAssistant(error=RuntimeError("CERTIFICATE_VERIFY_FAILED")))
    response = client.post("/chat", json=QUESTION)
    assert response.status_code == 502
    assert response.json()["detail"] == AI_FAILED_MESSAGE


def test_invalid_requests_are_rejected_before_the_assistant_runs():
    fake = use_assistant(FakeAssistant(AssistantReply(text="x", recommended_products=[])))
    invalid_bodies = [
        {"messages": []},                                           # empty conversation
        {"messages": [{"role": "system", "text": "hi"}]},           # unknown role
        {"messages": [{"role": "user", "text": ""}]},               # empty text
        {"messages": [{"role": "user", "text": "א" * 501}]},        # user text too long
        {"messages": [{"role": "user", "text": "hi"}] * 21},        # too many messages
        {"messages": [{"role": "user", "text": "hi"}, {"role": "assistant", "text": "hello"}]},  # last is not the user
    ]
    for body in invalid_bodies:
        assert client.post("/chat", json=body).status_code == 422, body
    assert fake.received is None  # the assistant (and Gemini) never ran


def test_an_earlier_assistant_reply_may_be_longer_than_a_user_message():
    use_assistant(FakeAssistant(AssistantReply(text="ok", recommended_products=[])))
    body = {"messages": [
        {"role": "user", "text": "מה יש במבצע?"},
        {"role": "assistant", "text": "א" * 1500},
        {"role": "user", "text": "תודה"},
    ]}
    assert client.post("/chat", json=body).status_code == 200

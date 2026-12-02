"""
The shapes of POST /chat (like DTO records in .NET).

Pydantic checks every request against these classes before our code runs
(like [Required] / [MaxLength] + automatic 400 in ASP.NET Core) — FastAPI returns 422 if they fail.
The limits keep requests small: a huge conversation would cost more Gemini tokens.
"""

from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator
from pydantic.alias_generators import to_camel

MAX_MESSAGES = 20             # how many messages of the conversation are accepted
MAX_USER_TEXT_LENGTH = 500    # what the customer types
MAX_TEXT_LENGTH = 2000        # the assistant's own earlier replies may be longer


class ChatMessage(BaseModel):
    # Literal = only these exact values are allowed (like an enum)
    role: Literal["user", "assistant"]
    text: str = Field(min_length=1, max_length=MAX_TEXT_LENGTH)

    @model_validator(mode="after")  # runs after the fields were checked (like IValidatableObject)
    def user_text_is_short(self) -> "ChatMessage":
        if self.role == "user" and len(self.text) > MAX_USER_TEXT_LENGTH:
            raise ValueError(f"a user message can have at most {MAX_USER_TEXT_LENGTH} characters")
        return self


class ChatRequest(BaseModel):
    # The whole conversation so far, oldest first (the service remembers nothing between requests)
    messages: list[ChatMessage] = Field(min_length=1, max_length=MAX_MESSAGES)

    @model_validator(mode="after")
    def last_message_is_from_the_user(self) -> "ChatRequest":
        if self.messages[-1].role != "user":  # [-1] = the last item
            raise ValueError("the last message must be from the user")
        return self


class ChatResponse(BaseModel):
    # Field names are snake_case in Python, camelCase in JSON (reply, recommendedProducts) — like .NET's JSON
    model_config = ConfigDict(alias_generator=to_camel, populate_by_name=True)

    reply: str
    # The full product details as .NET returned them in search_products (id, name, finalPrice...)
    recommended_products: list[dict[str, Any]]

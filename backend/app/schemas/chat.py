from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator

from backend.app.core.config import get_settings


class Message(BaseModel):
    model_config = ConfigDict(extra="forbid")
    role: Literal["system", "user", "assistant"]
    content: str

    @field_validator("content")
    @classmethod
    def nonempty(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("Message content must not be empty")
        if len(value) > get_settings().max_message_chars:
            raise ValueError("Message content exceeds the configured character limit")
        return value


class ChatRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    model: str | None = None
    messages: list[Message] = Field(min_length=1, max_length=get_settings().max_history_messages)
    temperature: float = Field(
        default_factory=lambda: get_settings().default_temperature, ge=0, le=2
    )
    max_tokens: int = Field(default_factory=lambda: get_settings().default_max_tokens, ge=1, le=512)

    @field_validator("model")
    @classmethod
    def valid_model(cls, value: str | None) -> str | None:
        if value is not None and (not value.strip() or len(value) > 200):
            raise ValueError("Model name must be nonempty and at most 200 characters")
        return value


class ChatResponse(BaseModel):
    model: str
    message: Message
    done: bool
    duration_ms: float | None = None
    usage: dict[str, int] | None = None

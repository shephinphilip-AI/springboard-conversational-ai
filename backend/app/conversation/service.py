import logging
import time

from backend.app.core.config import get_settings
from backend.app.core.exceptions import ModelUnavailable
from backend.app.providers.base import LLMProvider
from backend.app.schemas.chat import ChatRequest, ChatResponse, Message

logger = logging.getLogger(__name__)


class ConversationService:
    def __init__(self, provider: LLMProvider):
        self.provider = provider

    async def chat(self, request: ChatRequest) -> ChatResponse:
        if len(request.messages) > get_settings().max_history_messages:
            raise ValueError("Conversation exceeds the configured history limit")
        model = request.model or get_settings().ollama_default_model
        available = await self.provider.list_models()
        if model not in {item["name"] for item in available}:
            raise ModelUnavailable(f"Model '{model}' is not installed locally")
        logger.info("chat started model=%s message_count=%d", model, len(request.messages))
        started = time.perf_counter()
        result = await self.provider.generate(request.model_copy(update={"model": model}))
        duration_ms = (time.perf_counter() - started) * 1000
        metrics = {}
        if "prompt_eval_count" in result:
            metrics["prompt_tokens"] = result["prompt_eval_count"]
        if "eval_count" in result:
            metrics["completion_tokens"] = result["eval_count"]
        response = ChatResponse(
            model=result.get("model", model),
            message=Message(role="assistant", content=result.get("message", {}).get("content", "")),
            done=bool(result.get("done", True)),
            duration_ms=duration_ms,
            usage=metrics or None,
        )
        logger.info(
            "chat completed model=%s duration_ms=%.1f usage=%s",
            model,
            duration_ms,
            metrics or "unavailable",
        )
        return response

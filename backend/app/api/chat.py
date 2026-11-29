import json
import logging

from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import StreamingResponse

from backend.app.conversation.service import ConversationService
from backend.app.core.config import get_settings
from backend.app.core.exceptions import (
    ModelUnavailable,
    ProviderFailure,
    ProviderTimeout,
    ProviderUnavailable,
)
from backend.app.schemas.chat import ChatRequest, ChatResponse

router = APIRouter()
logger = logging.getLogger(__name__)


@router.post("/api/v1/chat", response_model=ChatResponse)
async def chat(body: ChatRequest, request: Request):
    try:
        return await ConversationService(request.app.state.provider).chat(body)
    except ModelUnavailable as exc:
        raise HTTPException(404, str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(422, str(exc)) from exc
    except ProviderTimeout as exc:
        raise HTTPException(504, "Inference timed out") from exc
    except ProviderUnavailable as exc:
        raise HTTPException(503, "Ollama is unavailable") from exc
    except ProviderFailure as exc:
        raise HTTPException(502, str(exc)) from exc


@router.post("/api/v1/chat/stream")
async def chat_stream(body: ChatRequest, request: Request):
    if len(body.messages) > get_settings().max_history_messages:
        raise HTTPException(422, "Conversation exceeds the configured history limit")
    provider = request.app.state.provider
    model = body.model or get_settings().ollama_default_model
    try:
        available = await provider.list_models()
    except ProviderTimeout as exc:
        raise HTTPException(504, "Ollama request timed out") from exc
    except ProviderUnavailable as exc:
        raise HTTPException(503, "Ollama is unavailable") from exc
    if model not in {item["name"] for item in available}:
        raise HTTPException(404, f"Model '{model}' is not installed locally")

    async def events():
        try:
            async for chunk in provider.stream(body):
                if "error" in chunk:
                    payload = json.dumps({"message": "Inference failed"}, separators=(",", ":"))
                    yield f"event: error\ndata: {payload}\n\n"
                    return
                content = chunk.get("message", {}).get("content", "")
                if content:
                    payload = json.dumps(
                        {"content": content}, ensure_ascii=False, separators=(",", ":")
                    )
                    yield f"event: token\ndata: {payload}\n\n"
                if chunk.get("done"):
                    payload = json.dumps({"done": True}, separators=(",", ":"))
                    yield f"event: done\ndata: {payload}\n\n"
                    return
            payload = json.dumps(
                {"message": "Inference stream ended before completion"},
                separators=(",", ":"),
            )
            yield f"event: error\ndata: {payload}\n\n"
        except (ProviderTimeout, ProviderUnavailable, ProviderFailure) as exc:
            logger.warning("stream failed error_type=%s", type(exc).__name__)
            payload = json.dumps({"message": str(exc)}, separators=(",", ":"))
            yield f"event: error\ndata: {payload}\n\n"
        except Exception:
            logger.exception("unexpected stream failure")
            payload = json.dumps({"message": "Unexpected inference error"}, separators=(",", ":"))
            yield f"event: error\ndata: {payload}\n\n"

    return StreamingResponse(
        events(),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )

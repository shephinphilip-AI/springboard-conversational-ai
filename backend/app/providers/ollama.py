import json
import logging
from collections.abc import AsyncIterator
from typing import Any

import httpx

from backend.app.core.config import get_settings
from backend.app.core.exceptions import ProviderFailure, ProviderTimeout, ProviderUnavailable
from backend.app.schemas.chat import ChatRequest

logger = logging.getLogger(__name__)


class OllamaProvider:
    def __init__(
        self,
        base_url: str | None = None,
        timeout: float | None = None,
        transport: httpx.AsyncBaseTransport | None = None,
    ):
        settings = get_settings()
        self.base_url = (base_url or settings.ollama_base_url).rstrip("/")
        self.timeout = timeout or settings.ollama_timeout
        self.client = httpx.AsyncClient(
            base_url=self.base_url, timeout=self.timeout, transport=transport
        )

    async def check_available(self) -> bool:
        try:
            response = await self.client.get("/api/tags")
            return response.is_success
        except httpx.HTTPError:
            return False

    async def list_models(self) -> list[dict[str, Any]]:
        try:
            response = await self.client.get("/api/tags")
            response.raise_for_status()
            data = response.json()
            return [
                {"name": item["name"], "size": item.get("size", 0)}
                for item in data["models"]
                if not item.get("remote_model") and not item.get("remote_host")
            ]
        except httpx.TimeoutException as exc:
            raise ProviderTimeout("Ollama model listing timed out") from exc
        except (httpx.HTTPError, ValueError, KeyError, TypeError) as exc:
            raise ProviderUnavailable("Ollama model listing failed") from exc

    def _payload(self, request: ChatRequest) -> dict[str, Any]:
        settings = get_settings()
        return {
            "model": request.model or settings.ollama_default_model,
            "messages": [message.model_dump() for message in request.messages],
            "stream": True,
            "options": {
                "temperature": request.temperature,
                "num_predict": request.max_tokens,
                "num_ctx": settings.ollama_context_window,
            },
        }

    async def stream(self, request: ChatRequest) -> AsyncIterator[dict[str, Any]]:
        try:
            async with self.client.stream(
                "POST", "/api/chat", json=self._payload(request)
            ) as response:
                if response.status_code == 404:
                    raise ProviderFailure("Requested model is unavailable in Ollama")
                response.raise_for_status()
                async for line in response.aiter_lines():
                    if not line:
                        continue
                    try:
                        yield json.loads(line)
                    except json.JSONDecodeError as exc:
                        raise ProviderFailure("Ollama returned malformed streaming data") from exc
        except httpx.TimeoutException as exc:
            raise ProviderTimeout("Ollama inference timed out") from exc
        except httpx.ConnectError as exc:
            raise ProviderUnavailable("Ollama is unavailable") from exc
        except httpx.HTTPStatusError as exc:
            raise ProviderFailure(f"Ollama returned HTTP {exc.response.status_code}") from exc
        except httpx.HTTPError as exc:
            raise ProviderUnavailable("Ollama request failed") from exc

    async def generate(self, request: ChatRequest) -> dict[str, Any]:
        result: dict[str, Any] = {"message": {"role": "assistant", "content": ""}, "done": False}
        async for chunk in self.stream(request):
            if "error" in chunk:
                raise ProviderFailure("Ollama inference failed")
            if chunk.get("message"):
                result["message"]["content"] += chunk["message"].get("content", "")
            result.update({key: value for key, value in chunk.items() if key != "message"})
        return result

    async def aclose(self) -> None:
        await self.client.aclose()

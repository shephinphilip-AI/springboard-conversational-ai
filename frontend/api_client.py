import json

import httpx


class BackendError(Exception):
    pass


class APIClient:
    def __init__(self, base_url: str):
        self.base_url = base_url.rstrip("/")

    def get_health(self) -> dict:
        return self._get("/health")

    def get_ollama_health(self) -> dict:
        return self._get("/api/v1/health/ollama")

    def get_models(self) -> dict:
        return self._get("/api/v1/models")

    def stream_chat(self, payload: dict):
        try:
            with httpx.stream(
                "POST", f"{self.base_url}/api/v1/chat/stream", json=payload, timeout=None
            ) as response:
                if response.is_error:
                    try:
                        detail = response.json().get("detail", "Backend request failed")
                    except (ValueError, json.JSONDecodeError):
                        detail = "Backend request failed"
                    raise BackendError(str(detail))
                event = "message"
                data = []
                for line in response.iter_lines():
                    if not line:
                        if data:
                            yield event, json.loads("\n".join(data))
                        event, data = "message", []
                    elif line.startswith("event:"):
                        event = line[6:].strip()
                    elif line.startswith("data:"):
                        data.append(line[5:].strip())
                if data:
                    yield event, json.loads("\n".join(data))
        except httpx.HTTPError as exc:
            raise BackendError("Could not connect to the Springboard backend") from exc

    def _get(self, path: str) -> dict:
        try:
            response = httpx.get(f"{self.base_url}{path}", timeout=5)
            response.raise_for_status()
            return response.json()
        except httpx.HTTPStatusError as exc:
            try:
                detail = exc.response.json().get("detail", "Backend request failed")
            except ValueError:
                detail = "Backend request failed"
            raise BackendError(str(detail)) from exc
        except httpx.HTTPError as exc:
            raise BackendError("Could not connect to the Springboard backend") from exc

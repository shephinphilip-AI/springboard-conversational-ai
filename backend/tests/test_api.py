import json

import httpx
import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient

from backend.app.main import create_app


class FakeProvider:
    def __init__(self):
        self.last_request = None

    async def check_available(self):
        return True

    async def list_models(self):
        return [
            {"name": "qwen2.5:3b", "size": 100},
            {"name": "qwen2.5:0.5b", "size": 50},
        ]

    async def generate(self, request):
        self.last_request = request
        return {
            "model": request.model,
            "message": {"role": "assistant", "content": "Hello!"},
            "done": True,
            "total_duration": 100,
            "prompt_eval_count": 2,
            "eval_count": 1,
        }

    async def stream(self, request):
        yield {"message": {"content": "Hello"}, "done": False}
        yield {"message": {"content": "!"}, "done": True}

    async def aclose(self):
        pass


@pytest_asyncio.fixture
async def client():
    app = create_app(provider=FakeProvider())
    provider = FakeProvider()
    app.state.provider = provider
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as test_client:
        test_client.provider = provider
        yield test_client
    await provider.aclose()


async def test_liveness_models_and_ollama_health(client):
    assert (await client.get("/health")).json()["status"] == "healthy"
    assert (await client.get("/api/v1/health/ollama")).json()["model_count"] == 2
    assert (await client.get("/api/v1/models")).json()["models"][0]["name"] == "qwen2.5:3b"


async def test_chat_maps_options_and_returns_metrics(client):
    response = await client.post(
        "/api/v1/chat",
        json={
            "model": "qwen2.5:3b",
            "messages": [{"role": "user", "content": "Hi"}],
        },
    )
    assert response.status_code == 200
    assert response.json()["message"]["content"] == "Hello!"
    assert response.json()["usage"]["completion_tokens"] == 1


async def test_model_selection_and_history_are_forwarded(client):
    response = await client.post(
        "/api/v1/chat",
        json={
            "model": "qwen2.5:3b",
            "messages": [
                {"role": "system", "content": "Be concise"},
                {"role": "user", "content": "First"},
                {"role": "assistant", "content": "Answer"},
                {"role": "user", "content": "Follow up"},
            ],
        },
    )
    assert response.status_code == 200
    assert response.json()["model"] == "qwen2.5:3b"
    assert [item.content for item in client.provider.last_request.messages] == [
        "Be concise",
        "First",
        "Answer",
        "Follow up",
    ]


async def test_uninstalled_model_rejected(client):
    response = await client.post(
        "/api/v1/chat",
        json={"model": "unknown:latest", "messages": [{"role": "user", "content": "Hi"}]},
    )
    assert response.status_code == 404


@pytest.mark.parametrize(
    "messages",
    [[], [{"role": "tool", "content": "x"}], [{"role": "user", "content": " "}]],
)
async def test_invalid_messages_rejected(client, messages):
    response = await client.post("/api/v1/chat", json={"messages": messages})
    assert response.status_code == 422


async def test_chat_stream_emits_sse_events(client):
    response = await client.post(
        "/api/v1/chat/stream",
        json={"messages": [{"role": "user", "content": "Hi"}]},
    )
    assert response.status_code == 200
    assert 'event: token\ndata: {"content":"Hello"}' in response.text
    assert 'event: done\ndata: {"done":true}' in response.text


async def test_unavailable_provider_returns_503():
    class Down(FakeProvider):
        async def check_available(self):
            return False

    provider = Down()
    app = create_app(provider=provider)
    app.state.provider = provider
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as test_client:
        assert (await test_client.get("/api/v1/health/ollama")).status_code == 503


@pytest.mark.asyncio
async def test_ollama_provider_maps_options_and_parses_ndjson():
    from backend.app.providers.ollama import OllamaProvider
    from backend.app.schemas.chat import ChatRequest, Message

    seen = {}

    def handler(request):
        seen["body"] = json.loads(request.content)
        return httpx.Response(
            200,
            content=b'{"message":{"content":"ok"},"done":true}\n',
            headers={"content-type": "application/x-ndjson"},
        )

    provider = OllamaProvider("http://ollama", 10, transport=httpx.MockTransport(handler))
    req = ChatRequest(messages=[Message(role="user", content="Hi")])
    result = await provider.generate(req)
    assert result["message"]["content"] == "ok"
    assert seen["body"]["options"]["num_predict"] == 512
    assert seen["body"]["options"]["num_ctx"] == 2048
    await provider.aclose()


@pytest.mark.asyncio
async def test_ollama_provider_rejects_malformed_ndjson():
    from backend.app.core.exceptions import ProviderFailure
    from backend.app.providers.ollama import OllamaProvider
    from backend.app.schemas.chat import ChatRequest, Message

    transport = httpx.MockTransport(lambda request: httpx.Response(200, content=b"not-json\n"))
    provider = OllamaProvider("http://ollama", 10, transport=transport)
    request = ChatRequest(messages=[Message(role="user", content="Hi")])
    with pytest.raises(ProviderFailure, match="malformed"):
        async for _ in provider.stream(request):
            pass
    await provider.aclose()


@pytest.mark.asyncio
async def test_ollama_model_discovery_excludes_remote_aliases():
    from backend.app.providers.ollama import OllamaProvider

    transport = httpx.MockTransport(
        lambda request: httpx.Response(
            200,
            json={
                "models": [
                    {"name": "local:1b", "size": 100},
                    {"name": "cloud:latest", "size": 1, "remote_model": "cloud:latest"},
                ]
            },
        )
    )
    provider = OllamaProvider("http://ollama", 10, transport=transport)
    assert await provider.list_models() == [{"name": "local:1b", "size": 100}]
    await provider.aclose()


def test_configuration_defaults():
    from backend.app.core.config import Settings

    settings = Settings(_env_file=None)
    assert settings.ollama_context_window == 2048
    assert settings.default_max_tokens == 512

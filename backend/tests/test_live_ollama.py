import os

import pytest

from backend.app.providers.ollama import OllamaProvider
from backend.app.schemas.chat import ChatRequest, Message

pytestmark = pytest.mark.skipif(
    os.getenv("SPRINGBOARD_LIVE_TEST") != "1",
    reason="Set SPRINGBOARD_LIVE_TEST=1 to run the optional local inference smoke test",
)


@pytest.mark.asyncio
async def test_live_ollama_smoke():
    provider = OllamaProvider()
    try:
        assert await provider.check_available()
        models = await provider.list_models()
        assert models
        response = await provider.generate(
            ChatRequest(
                model=models[0]["name"],
                messages=[Message(role="user", content="Reply with the word ready.")],
                max_tokens=16,
            )
        )
        assert response["message"]["content"].strip()
    finally:
        await provider.aclose()

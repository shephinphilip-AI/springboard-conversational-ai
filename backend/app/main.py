import logging
import time
from contextlib import asynccontextmanager
from uuid import uuid4

from fastapi import FastAPI

from backend.app.api.router import router
from backend.app.core.config import get_settings
from backend.app.core.logging import configure_logging
from backend.app.providers.ollama import OllamaProvider

logger = logging.getLogger(__name__)


def create_app(provider=None) -> FastAPI:
    settings = get_settings()
    configure_logging(settings.log_level)
    actual_provider = provider or OllamaProvider()

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        app.state.provider = actual_provider
        try:
            yield
        finally:
            await actual_provider.aclose()

    app = FastAPI(title=settings.app_name, version=settings.app_version, lifespan=lifespan)

    @app.middleware("http")
    async def request_logging(request, call_next):
        request_id = uuid4().hex
        started = time.perf_counter()
        try:
            response = await call_next(request)
            response.headers["X-Request-ID"] = request_id
            logger.info(
                "request completed request_id=%s method=%s path=%s status=%d duration_ms=%.1f",
                request_id,
                request.method,
                request.url.path,
                response.status_code,
                (time.perf_counter() - started) * 1000,
            )
            return response
        except Exception:
            logger.exception("request failed request_id=%s path=%s", request_id, request.url.path)
            raise

    app.include_router(router)
    return app


app = create_app()

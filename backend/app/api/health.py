from fastapi import APIRouter, HTTPException, Request

from backend.app.core.config import get_settings
from backend.app.core.exceptions import ProviderTimeout, ProviderUnavailable
from backend.app.schemas.health import HealthResponse

router = APIRouter()


@router.get("/health", response_model=HealthResponse)
async def liveness():
    settings = get_settings()
    return HealthResponse(
        status="healthy", application=settings.app_name, version=settings.app_version
    )


@router.get("/api/v1/health/ollama")
async def ollama_health(request: Request):
    provider = request.app.state.provider
    try:
        available = await provider.check_available()
        if not available:
            raise HTTPException(status_code=503, detail="Ollama is unavailable")
        models = await provider.list_models()
    except ProviderTimeout as exc:
        raise HTTPException(status_code=503, detail="Ollama health check timed out") from exc
    except ProviderUnavailable as exc:
        raise HTTPException(status_code=503, detail="Ollama is unavailable") from exc
    return {"status": "available", "model_count": len(models)}

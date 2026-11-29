from fastapi import APIRouter, HTTPException, Request

from backend.app.core.config import get_settings
from backend.app.core.exceptions import ProviderTimeout, ProviderUnavailable
from backend.app.schemas.models import ModelsResponse

router = APIRouter()


@router.get("/api/v1/models", response_model=ModelsResponse)
async def list_models(request: Request):
    try:
        models = await request.app.state.provider.list_models()
    except ProviderTimeout as exc:
        raise HTTPException(504, "Ollama request timed out") from exc
    except ProviderUnavailable as exc:
        raise HTTPException(503, "Ollama is unavailable") from exc
    return ModelsResponse(models=models, default_model=get_settings().ollama_default_model)

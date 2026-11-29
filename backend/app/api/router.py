from fastapi import APIRouter

from backend.app.api import chat, health, models

router = APIRouter()
router.include_router(health.router)
router.include_router(models.router)
router.include_router(chat.router)

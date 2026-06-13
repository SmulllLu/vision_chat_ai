"""API v1 Router — 聚合所有 v1 路由"""

from fastapi import APIRouter

from app.api.v1 import asr, chat, tts, vision

router = APIRouter(prefix="/api/v1")
router.include_router(chat.router)
router.include_router(vision.router)
router.include_router(asr.router)
router.include_router(tts.router)

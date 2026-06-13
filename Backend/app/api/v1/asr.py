"""ASR API — 语音识别端点"""

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from app.core.deps import get_settings, resolve_asr_provider
from app.providers.base import ASRProvider, ASRResult
from app.config import Settings

router = APIRouter(prefix="/asr", tags=["asr"])


class ASRRequest(BaseModel):
    audio_base64: str
    format: str = "pcm"
    rate: int = 16000


class ASRResponse(BaseModel):
    text: str
    confidence: float | None = None


@router.post("", response_model=ASRResponse)
async def transcribe(
    body: ASRRequest,
    settings: Settings = Depends(get_settings),
    asr: ASRProvider = Depends(resolve_asr_provider),
):
    try:
        result: ASRResult = await asr.transcribe(
            audio_base64=body.audio_base64,
            fmt=body.format,
            rate=body.rate,
        )
        return ASRResponse(text=result.text, confidence=result.confidence)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

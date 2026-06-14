"""TTS API — 语音合成端点"""

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from app.core.deps import get_settings, resolve_tts_provider
from app.providers.base import TTSProvider, TTSResult
from app.config import Settings

router = APIRouter(prefix="/tts", tags=["tts"])


class TTSRequest(BaseModel):
    text: str
    voice: str = "default"
    format: str = "mp3"


class TTSResponse(BaseModel):
    audio_base64: str = ""
    audio_url: str = ""
    format: str


@router.post("", response_model=TTSResponse)
async def synthesize(
    body: TTSRequest,
    settings: Settings = Depends(get_settings),
    tts: TTSProvider = Depends(resolve_tts_provider),
):
    try:
        result: TTSResult = await tts.synthesize(
            text=body.text,
            voice=body.voice,
            fmt=body.format,
        )
        return TTSResponse(
            audio_base64=result.audio_base64,
            audio_url=result.audio_url,
            format=result.fmt,
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

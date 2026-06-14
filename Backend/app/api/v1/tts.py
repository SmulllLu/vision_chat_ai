"""TTS API — 语音合成端点"""

import httpx
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field

from app.core.deps import get_settings, resolve_tts_provider
from app.providers.base import TTSProvider, TTSResult
from app.config import Settings

router = APIRouter(prefix="/tts", tags=["tts"])


class TTSRequest(BaseModel):
    text: str = Field(min_length=1, max_length=5000)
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
    except httpx.HTTPStatusError as e:
        status_code = e.response.status_code
        # 上游 4xx 映射为客户端错误，5xx 映射为网关错误
        http_status = 400 if 400 <= status_code < 500 else 502
        raise HTTPException(status_code=http_status, detail=f"语音合成服务返回错误: {status_code}")
    except httpx.RequestError as e:
        raise HTTPException(status_code=503, detail="语音合成服务不可达，请稍后重试")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"语音合成失败: {str(e)}")

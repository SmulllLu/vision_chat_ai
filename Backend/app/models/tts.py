"""TTS API 请求/响应模型"""

from pydantic import BaseModel, Field


class TTSRequest(BaseModel):
    text: str = Field(min_length=1, max_length=5000)
    voice: str | None = None
    format: str = Field(default="mp3")


class TTSResponse(BaseModel):
    audio_base64: str = ""
    audio_url: str = ""
    format: str
    duration_ms: int | None = None

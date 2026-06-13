"""ASR API 请求/响应模型"""

from pydantic import BaseModel, Field


class ASRRequest(BaseModel):
    audio_base64: str = Field(description="PCM/WAV 音频 base64 编码")
    format: str = Field(default="pcm", description="音频格式: pcm, wav")
    rate: int = Field(default=16000, description="采样率")


class ASRResponse(BaseModel):
    text: str
    confidence: float | None = None
    duration_ms: int | None = None

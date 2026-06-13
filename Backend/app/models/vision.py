"""Vision API 请求/响应模型"""

from pydantic import BaseModel, Field


class VisionRequest(BaseModel):
    image_base64: str | None = Field(default=None, description="单张图片 base64")
    images_base64: list[str] | None = Field(
        default=None, description="多帧图片 base64 列表"
    )
    prompt: str = Field(default="请描述这张图片/这些图片中的内容。")
    max_tokens: int = Field(default=1024, ge=1, le=8192)


class VisionResponse(BaseModel):
    description: str
    usage: "VisionUsage | None" = None


class VisionUsage(BaseModel):
    prompt_tokens: int
    completion_tokens: int
    total_tokens: int

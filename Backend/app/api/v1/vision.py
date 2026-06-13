"""Vision API — 图片/视频帧分析端点"""

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from app.core.deps import get_settings, resolve_vision_provider
from app.providers.base import VisionProvider, VisionResult
from app.config import Settings

router = APIRouter(prefix="/vision", tags=["vision"])


class VisionRequest(BaseModel):
    images_base64: list[str]
    prompt: str = "请描述这张图片中的内容。"
    max_tokens: int = 1024


class VisionResponse(BaseModel):
    description: str
    usage: dict


@router.post("", response_model=VisionResponse)
async def analyze_image(
    body: VisionRequest,
    settings: Settings = Depends(get_settings),
    vision: VisionProvider = Depends(resolve_vision_provider),
):
    try:
        result: VisionResult = await vision.analyze(
            images_base64=body.images_base64,
            prompt=body.prompt,
            max_tokens=body.max_tokens,
        )
        return VisionResponse(
            description=result.description,
            usage={
                "prompt_tokens": result.prompt_tokens,
                "completion_tokens": result.completion_tokens,
                "total_tokens": result.total_tokens,
            },
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

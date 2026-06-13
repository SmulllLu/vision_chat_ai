"""Chat API — 多模态对话端点"""

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from pydantic import BaseModel

from app.core.deps import get_settings, resolve_llm_provider, resolve_vision_provider
from app.providers.base import ChatResult, LLMProvider, VisionProvider
from app.services.chat import ChatService
from app.config import Settings

router = APIRouter(prefix="/chat", tags=["chat"])


class ChatRequest(BaseModel):
    messages: list[dict]
    images_base64: list[str] | None = None
    model: str | None = None
    max_tokens: int = 2048
    temperature: float = 0.7
    stream: bool = False


class ChatResponse(BaseModel):
    message: dict
    usage: dict | None = None


def _build_service(
    settings: Settings, llm: LLMProvider, vision: VisionProvider
) -> ChatService:
    return ChatService(llm=llm, vision=vision)


@router.post("", response_model=ChatResponse)
async def chat(
    body: ChatRequest,
    settings: Settings = Depends(get_settings),
    llm: LLMProvider = Depends(resolve_llm_provider),
    vision: VisionProvider = Depends(resolve_vision_provider),
):
    service = _build_service(settings, llm, vision)
    try:
        result: ChatResult = await service.chat(
            messages=body.messages,
            images_base64=body.images_base64,
            model=body.model,
            max_tokens=body.max_tokens,
            temperature=body.temperature,
        )
        return ChatResponse(
            message={"role": "assistant", "content": result.content},
            usage={
                "prompt_tokens": result.prompt_tokens,
                "completion_tokens": result.completion_tokens,
                "total_tokens": result.total_tokens,
            },
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/stream")
async def chat_stream(
    body: ChatRequest,
    settings: Settings = Depends(get_settings),
    llm: LLMProvider = Depends(resolve_llm_provider),
    vision: VisionProvider = Depends(resolve_vision_provider),
):
    service = _build_service(settings, llm, vision)

    async def generate():
        async for chunk in service.chat_stream(
            messages=body.messages,
            images_base64=body.images_base64,
            model=body.model,
            max_tokens=body.max_tokens,
            temperature=body.temperature,
        ):
            yield f"data: {chunk}\n\n"
        yield "data: [DONE]\n\n"

    return StreamingResponse(generate(), media_type="text/event-stream")

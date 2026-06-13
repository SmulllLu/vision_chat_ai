"""
依赖注入 — 提供 Settings 和各 Provider 实例
"""

from app.config import get_settings
from app.providers import get_asr_provider, get_llm_provider, get_tts_provider, get_vision_provider


async def resolve_vision_provider():
    return get_vision_provider()


async def resolve_llm_provider():
    return get_llm_provider()


async def resolve_asr_provider():
    return get_asr_provider()


async def resolve_tts_provider():
    return get_tts_provider()

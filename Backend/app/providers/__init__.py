"""Provider 工厂 — 根据配置创建对应的 Provider 实例"""

from app.config import get_settings
from app.providers.asr.baidu import BaiduASRProvider
from app.providers.llm.bailian import BailianLLMProvider, BailianVisionProvider
from app.providers.mock import (
    MockASRProvider,
    MockLLMProvider,
    MockTTSProvider,
    MockVisionProvider,
)
from app.providers.tts.bailian import BailianTTSProvider

_vision: object = None
_llm: object = None
_asr: object = None
_tts: object = None


def get_vision_provider() -> BailianVisionProvider | MockVisionProvider:
    global _vision
    if _vision is None:
        s = get_settings()
        if s.vision_provider == "mock":
            _vision = MockVisionProvider(test_mode=True)
        else:
            _vision = BailianVisionProvider(
                api_key=s.bailian_api_key,
                base_url=s.bailian_base_url,
                model=s.vision_model,
            )
    return _vision


def get_llm_provider() -> BailianLLMProvider | MockLLMProvider:
    global _llm
    if _llm is None:
        s = get_settings()
        if s.llm_provider == "mock":
            _llm = MockLLMProvider(test_mode=True)
        else:
            _llm = BailianLLMProvider(
                api_key=s.bailian_api_key,
                base_url=s.bailian_base_url,
                model=s.llm_model,
            )
    return _llm


def get_asr_provider() -> BaiduASRProvider | MockASRProvider:
    global _asr
    if _asr is None:
        s = get_settings()
        if s.asr_provider == "mock":
            _asr = MockASRProvider(test_mode=True)
        else:
            _asr = BaiduASRProvider(
                api_key=s.baidu_api_key,
                secret_key=s.baidu_secret_key,
                asr_url=s.baidu_asr_url,
                fmt=s.baidu_asr_format,
                rate=s.baidu_asr_rate,
            )
    return _asr


def get_tts_provider() -> BailianTTSProvider | MockTTSProvider:
    global _tts
    if _tts is None:
        s = get_settings()
        if s.tts_provider == "mock":
            _tts = MockTTSProvider(test_mode=True)
        else:
            _tts = BailianTTSProvider(
                api_key=s.bailian_api_key,
                tts_url=s.bailian_tts_url,
                model=s.tts_model,
                voice=s.tts_voice,
            )
    return _tts

"""Provider 抽象基类"""

import sys
from abc import ABC, abstractmethod
from typing import AsyncIterator

if sys.version_info >= (3, 11):
    from typing import Never
else:
    from typing import NoReturn as Never


class BaseProvider(ABC):
    """所有 Provider 的基类"""

    def __init__(self, test_mode: bool = False):
        self.test_mode = test_mode


class VisionProvider(BaseProvider):
    """视觉理解 Provider"""

    @abstractmethod
    async def analyze(
        self, images_base64: list[str], prompt: str, max_tokens: int = 1024
    ) -> "VisionResult": ...

    @abstractmethod
    async def analyze_stream(
        self, images_base64: list[str], prompt: str, max_tokens: int = 1024
    ) -> AsyncIterator[str]: ...


class ASRProvider(BaseProvider):
    """语音识别 Provider"""

    @abstractmethod
    async def transcribe(
        self, audio_base64: str, fmt: str = "pcm", rate: int = 16000
    ) -> "ASRResult": ...


class TTSProvider(BaseProvider):
    """语音合成 Provider"""

    @abstractmethod
    async def synthesize(
        self, text: str, voice: str = "default", fmt: str = "mp3"
    ) -> "TTSResult": ...


class LLMProvider(BaseProvider):
    """大语言模型 Provider"""

    @abstractmethod
    async def chat(
        self,
        messages: list[dict],
        model: str | None = None,
        max_tokens: int = 2048,
        temperature: float = 0.7,
    ) -> "ChatResult": ...

    @abstractmethod
    async def chat_stream(
        self,
        messages: list[dict],
        model: str | None = None,
        max_tokens: int = 2048,
        temperature: float = 0.7,
    ) -> AsyncIterator[str]: ...


# ---- Result dataclasses ----


class VisionResult:
    __slots__ = ("description", "prompt_tokens", "completion_tokens", "total_tokens")

    def __init__(
        self,
        description: str,
        prompt_tokens: int = 0,
        completion_tokens: int = 0,
        total_tokens: int = 0,
    ):
        self.description = description
        self.prompt_tokens = prompt_tokens
        self.completion_tokens = completion_tokens
        self.total_tokens = total_tokens


class ASRResult:
    __slots__ = ("text", "confidence", "duration_ms")

    def __init__(self, text: str, confidence: float = 0.0, duration_ms: int = 0):
        self.text = text
        self.confidence = confidence
        self.duration_ms = duration_ms


class TTSResult:
    __slots__ = ("audio_base64", "audio_url", "fmt", "duration_ms")

    def __init__(self, audio_base64: str = "", audio_url: str = "", fmt: str = "mp3", duration_ms: int = 0):
        self.audio_base64 = audio_base64
        self.audio_url = audio_url
        self.fmt = fmt
        self.duration_ms = duration_ms


class ChatResult:
    __slots__ = ("content", "finish_reason", "prompt_tokens", "completion_tokens", "total_tokens")

    def __init__(
        self,
        content: str,
        finish_reason: str = "stop",
        prompt_tokens: int = 0,
        completion_tokens: int = 0,
        total_tokens: int = 0,
    ):
        self.content = content
        self.finish_reason = finish_reason
        self.prompt_tokens = prompt_tokens
        self.completion_tokens = completion_tokens
        self.total_tokens = total_tokens

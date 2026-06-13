"""Mock Provider 实现 — 用于开发和测试"""

from app.providers.base import ASRProvider, ASRResult, ChatResult, LLMProvider, TTSProvider, TTSResult, VisionProvider, VisionResult


MOCK_VISION_TEXT = "这是一张测试图片。图片中显示了一个场景，包含自然风景和建筑物。"

MOCK_ASR_TEXT = "你好，请问今天天气怎么样？"

MOCK_AUDIO_BASE64 = "//uQxAAAAAAAAAAAAAAAAAAAAAAASW5mbwAAAA8AAAAFAAAHgAfHx8fHx8fHx8f..."

MOCK_CHAT_TEXT = "你好！我是 Vision Chat AI 助手。今天天气不错，适合出门活动。有什么我可以帮你的吗？"


class MockVisionProvider(VisionProvider):

    async def analyze(self, images_base64: list[str], prompt: str, max_tokens: int = 1024) -> VisionResult:
        count = len(images_base64)
        suffix = f" (共 {count} 帧)" if count > 1 else ""
        return VisionResult(
            description=f"[Mock] {MOCK_VISION_TEXT}{suffix}",
            prompt_tokens=count * 500,
            completion_tokens=150,
            total_tokens=count * 500 + 150,
        )

    async def analyze_stream(self, images_base64: list[str], prompt: str, max_tokens: int = 1024):
        result = await self.analyze(images_base64, prompt, max_tokens)
        for char in result.description:
            yield char


class MockASRProvider(ASRProvider):

    async def transcribe(self, audio_base64: str, fmt: str = "pcm", rate: int = 16000) -> ASRResult:
        return ASRResult(text=f"[Mock] {MOCK_ASR_TEXT}", confidence=0.99, duration_ms=2000)


class MockTTSProvider(TTSProvider):

    async def synthesize(self, text: str, voice: str = "default", fmt: str = "mp3") -> TTSResult:
        return TTSResult(audio_base64=MOCK_AUDIO_BASE64, fmt=fmt, duration_ms=len(text) * 80)


class MockLLMProvider(LLMProvider):

    async def chat(
        self, messages: list[dict], model: str | None = None, max_tokens: int = 2048, temperature: float = 0.7
    ) -> ChatResult:
        return ChatResult(
            content=f"[Mock] {MOCK_CHAT_TEXT}",
            finish_reason="stop",
            prompt_tokens=sum(len(m.get("content", "")) for m in messages) // 4,
            completion_tokens=80,
            total_tokens=sum(len(m.get("content", "")) for m in messages) // 4 + 80,
        )

    async def chat_stream(self, messages: list[dict], model: str | None = None, max_tokens: int = 2048, temperature: float = 0.7):
        result = await self.chat(messages, model, max_tokens, temperature)
        for char in result.content:
            yield char

"""Bailian TTS Provider — Qwen3-TTS"""

import httpx

from app.providers.base import TTSProvider, TTSResult


class BailianTTSProvider(TTSProvider):
    """百炼语音合成 — 使用 Qwen3-TTS"""

    def __init__(
        self,
        api_key: str,
        tts_url: str,
        model: str,
        voice: str = "zh_female_vv",
        test_mode: bool = False,
    ):
        super().__init__(test_mode)
        self.api_key = api_key
        self.tts_url = tts_url
        self.model = model
        self.voice = voice
        self._client: httpx.AsyncClient | None = None

    async def _get_client(self) -> httpx.AsyncClient:
        if self._client is None:
            self._client = httpx.AsyncClient(timeout=httpx.Timeout(30.0))
        return self._client

    async def synthesize(self, text: str, voice: str = "default", fmt: str = "mp3") -> TTSResult:
        use_voice = voice if voice != "default" else self.voice
        client = await self._get_client()
        response = await client.post(
            self.tts_url,
            headers={
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json",
            },
            json={
                "model": self.model,
                "input": {"text": text},
                "parameters": {
                    "voice": use_voice,
                    "format": fmt,
                },
            },
        )
        response.raise_for_status()
        data = response.json()
        audio_url = data.get("output", {}).get("audio_url", "")
        audio_b64 = ""
        if audio_url:
            resp = await client.get(audio_url)
            resp.raise_for_status()
            import base64
            audio_b64 = base64.b64encode(resp.content).decode("utf-8")
        return TTSResult(
            audio_base64=audio_b64,
            fmt=fmt,
            duration_ms=0,
        )

    async def close(self):
        if self._client:
            await self._client.aclose()
            self._client = None

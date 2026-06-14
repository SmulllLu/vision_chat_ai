"""Bailian TTS Provider — Qwen3-TTS Flash"""

import base64

import httpx

from app.providers.base import TTSProvider, TTSResult


class BailianTTSProvider(TTSProvider):
    """百炼语音合成 — 使用 Qwen3-TTS Flash"""

    def __init__(
        self,
        api_key: str,
        tts_url: str,
        model: str,
        voice: str = "Cherry",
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
                "input": {
                    "text": text,
                    "voice": use_voice,
                },
            },
        )
        response.raise_for_status()
        data = response.json()

        # API response: output.audio is a dict with url/data/expires_at fields
        output = data.get("output", {})
        audio_b64 = ""
        audio_info = output.get("audio") or output.get("audio_url") or {}

        if isinstance(audio_info, dict):
            audio_url = audio_info.get("url", "")
        elif isinstance(audio_info, str):
            audio_url = audio_info
        else:
            audio_url = ""

        # 同时返回 base64（前端播放）和 URL（备用）
        if audio_url:
            resp = await client.get(audio_url)
            resp.raise_for_status()
            audio_b64 = base64.b64encode(resp.content).decode("utf-8")
        else:
            audio_b64 = ""

        return TTSResult(
            audio_base64=audio_b64,
            audio_url=audio_url,
            fmt=fmt,
            duration_ms=0,
        )

    async def close(self):
        if self._client:
            await self._client.aclose()
            self._client = None

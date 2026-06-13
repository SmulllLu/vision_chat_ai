"""百度智能云 ASR Provider"""

import json
import time
from urllib.parse import urlencode

import httpx

from app.core.exceptions import ASRError, ProviderAuthError
from app.providers.base import ASRProvider, ASRResult

_BAIDU_TOKEN_URL = "https://aip.baidubce.com/oauth/2.0/token"


class BaiduASRProvider(ASRProvider):
    """百度语音识别 Provider"""

    def __init__(
        self,
        api_key: str,
        secret_key: str,
        asr_url: str,
        fmt: str = "pcm",
        rate: int = 16000,
        test_mode: bool = False,
    ):
        super().__init__(test_mode)
        self.api_key = api_key
        self.secret_key = secret_key
        self.asr_url = asr_url
        self.fmt = fmt
        self.rate = rate
        self._client: httpx.AsyncClient | None = None
        self._access_token: str = ""
        self._token_expires_at: float = 0

    async def _get_client(self) -> httpx.AsyncClient:
        if self._client is None:
            self._client = httpx.AsyncClient(timeout=httpx.Timeout(30.0))
        return self._client

    async def _get_access_token(self) -> str:
        now = time.time()
        if self._access_token and now < self._token_expires_at - 60:
            return self._access_token

        client = await self._get_client()
        params = urlencode({
            "grant_type": "client_credentials",
            "client_id": self.api_key,
            "client_secret": self.secret_key,
        })
        response = await client.post(f"{_BAIDU_TOKEN_URL}?{params}")
        response.raise_for_status()
        data = response.json()
        if "error" in data:
            raise ProviderAuthError(
                f"百度 access_token 获取失败: {data.get('error_description', data['error'])}",
                provider="baidu_asr",
            )
        self._access_token = data["access_token"]
        self._token_expires_at = now + data.get("expires_in", 2592000)
        return self._access_token

    async def transcribe(
        self, audio_base64: str, fmt: str = "pcm", rate: int = 16000
    ) -> ASRResult:
        use_fmt = fmt if fmt else self.fmt
        use_rate = rate if rate else self.rate
        token = await self._get_access_token()

        client = await self._get_client()

        # 计算原始音频字节数（百度要求原始数据长度，而非 base64 字符串长度）
        import base64 as _b64
        try:
            raw_bytes = _b64.b64decode(audio_base64)
            raw_len = len(raw_bytes)
        except Exception:
            raw_len = len(audio_base64)

        body = {
            "format": use_fmt,
            "rate": use_rate,
            "channel": 1,
            "cuid": "vision_chat_ai",
            "token": token,
            "speech": audio_base64,
            "len": raw_len,
        }
        try:
            response = await client.post(
                self.asr_url,
                json=body,
                headers={"Content-Type": "application/json"},
            )
            data = response.json()
            if data.get("err_no") != 0:
                raise ASRError(
                    f"百度 ASR 错误 ({data.get('err_no')}): {data.get('err_msg', '未知错误')}",
                    provider="baidu_asr",
                )
            result = data.get("result", [""])[0]
            return ASRResult(
                text=result,
                confidence=0.0,
                duration_ms=0,
            )
        except httpx.HTTPStatusError as e:
            raise ASRError(
                f"百度 ASR HTTP 错误: {e.response.status_code}",
                provider="baidu_asr",
                cause=e,
            )

    async def close(self):
        if self._client:
            await self._client.aclose()
            self._client = None

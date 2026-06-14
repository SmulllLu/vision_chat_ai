"""阿里云百炼 Bailian Provider — LLM + Vision"""

import json
from typing import AsyncIterator

import httpx

from app.providers.base import ChatResult, LLMProvider, VisionProvider, VisionResult


class BailianVisionProvider(VisionProvider):
    """百炼视觉理解 — 使用 qwen-plus 多模态能力"""

    def __init__(self, api_key: str, base_url: str, model: str, test_mode: bool = False):
        super().__init__(test_mode)
        self.api_key = api_key
        self.base_url = base_url.rstrip("/")
        self.model = model
        self._client: httpx.AsyncClient | None = None

    async def _get_client(self) -> httpx.AsyncClient:
        if self._client is None:
            self._client = httpx.AsyncClient(timeout=httpx.Timeout(60.0), trust_env=False)
        return self._client

    async def analyze(
        self, images_base64: list[str], prompt: str, max_tokens: int = 1024
    ) -> VisionResult:
        content: list[dict] = []
        for img in images_base64:
            content.append({
                "type": "image_url",
                "image_url": {"url": f"data:image/jpeg;base64,{img}"},
            })
        content.append({"type": "text", "text": prompt})

        messages = [{"role": "user", "content": content}]
        result = await self._call_api(messages, max_tokens)
        return VisionResult(
            description=result["content"],
            prompt_tokens=result.get("prompt_tokens", 0),
            completion_tokens=result.get("completion_tokens", 0),
            total_tokens=result.get("total_tokens", 0),
        )

    async def analyze_stream(
        self, images_base64: list[str], prompt: str, max_tokens: int = 1024
    ) -> AsyncIterator[str]:
        content: list[dict] = []
        for img in images_base64:
            content.append({
                "type": "image_url",
                "image_url": {"url": f"data:image/jpeg;base64,{img}"},
            })
        content.append({"type": "text", "text": prompt})

        messages = [{"role": "user", "content": content}]
        async for chunk in self._call_api_stream(messages, max_tokens):
            yield chunk

    async def _call_api(self, messages: list[dict], max_tokens: int) -> dict:
        client = await self._get_client()
        response = await client.post(
            f"{self.base_url}/chat/completions",
            headers={
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json",
            },
            json={
                "model": self.model,
                "messages": messages,
                "max_tokens": max_tokens,
            },
        )
        response.raise_for_status()
        data = response.json()
        choice = data["choices"][0]
        return {
            "content": choice["message"]["content"],
            "prompt_tokens": data.get("usage", {}).get("prompt_tokens", 0),
            "completion_tokens": data.get("usage", {}).get("completion_tokens", 0),
            "total_tokens": data.get("usage", {}).get("total_tokens", 0),
        }

    async def _call_api_stream(self, messages: list[dict], max_tokens: int) -> AsyncIterator[str]:
        client = await self._get_client()
        async with client.stream(
            "POST",
            f"{self.base_url}/chat/completions",
            headers={
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json",
            },
            json={
                "model": self.model,
                "messages": messages,
                "max_tokens": max_tokens,
                "stream": True,
            },
        ) as response:
            response.raise_for_status()
            async for line in response.aiter_lines():
                if line.startswith("data: "):
                    data = line[6:]
                    if data == "[DONE]":
                        break
                    try:
                        chunk = json.loads(data)
                        delta = chunk.get("choices", [{}])[0].get("delta", {})
                        if "content" in delta:
                            yield delta["content"]
                    except json.JSONDecodeError:
                        continue

    async def close(self):
        if self._client:
            await self._client.aclose()
            self._client = None


class BailianLLMProvider(LLMProvider):
    """百炼大语言模型 — 使用 qwen-plus"""

    def __init__(self, api_key: str, base_url: str, model: str, test_mode: bool = False):
        super().__init__(test_mode)
        self.api_key = api_key
        self.base_url = base_url.rstrip("/")
        self.model = model
        self._client: httpx.AsyncClient | None = None

    async def _get_client(self) -> httpx.AsyncClient:
        if self._client is None:
            self._client = httpx.AsyncClient(timeout=httpx.Timeout(60.0))
        return self._client

    async def chat(
        self, messages: list[dict], model: str | None = None, max_tokens: int = 2048, temperature: float = 0.7
    ) -> ChatResult:
        use_model = model or self.model
        client = await self._get_client()
        response = await client.post(
            f"{self.base_url}/chat/completions",
            headers={
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json",
            },
            json={
                "model": use_model,
                "messages": messages,
                "max_tokens": max_tokens,
                "temperature": temperature,
            },
        )
        response.raise_for_status()
        data = response.json()
        choice = data["choices"][0]
        return ChatResult(
            content=choice["message"]["content"],
            finish_reason=choice.get("finish_reason", "stop"),
            prompt_tokens=data.get("usage", {}).get("prompt_tokens", 0),
            completion_tokens=data.get("usage", {}).get("completion_tokens", 0),
            total_tokens=data.get("usage", {}).get("total_tokens", 0),
        )

    async def chat_stream(
        self, messages: list[dict], model: str | None = None, max_tokens: int = 2048, temperature: float = 0.7
    ) -> AsyncIterator[str]:
        use_model = model or self.model
        client = await self._get_client()
        async with client.stream(
            "POST",
            f"{self.base_url}/chat/completions",
            headers={
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json",
            },
            json={
                "model": use_model,
                "messages": messages,
                "max_tokens": max_tokens,
                "temperature": temperature,
                "stream": True,
            },
        ) as response:
            response.raise_for_status()
            async for line in response.aiter_lines():
                if line.startswith("data: "):
                    data = line[6:]
                    if data == "[DONE]":
                        break
                    try:
                        chunk = json.loads(data)
                        delta = chunk.get("choices", [{}])[0].get("delta", {})
                        if "content" in delta:
                            yield delta["content"]
                    except json.JSONDecodeError:
                        continue

    async def close(self):
        if self._client:
            await self._client.aclose()
            self._client = None

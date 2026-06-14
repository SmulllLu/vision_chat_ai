"""Chat Service — 多模态对话编排"""

from app.providers.base import LLMProvider, VisionProvider


class ChatService:

    def __init__(self, llm: LLMProvider, vision: VisionProvider):
        self.llm = llm
        self.vision = vision

    async def chat(
        self,
        messages: list[dict],
        images_base64: list[str] | None = None,
        model: str | None = None,
        max_tokens: int = 2048,
        temperature: float = 0.7,
    ):
        """普通对话，可选附带图片"""
        if images_base64 and len(images_base64) > 0:
            return await self._chat_with_images(messages, images_base64, model, max_tokens, temperature)
        return await self.llm.chat(messages, model=model, max_tokens=max_tokens, temperature=temperature)

    async def chat_stream(
        self,
        messages: list[dict],
        images_base64: list[str] | None = None,
        model: str | None = None,
        max_tokens: int = 2048,
        temperature: float = 0.7,
    ):
        """流式对话"""
        if images_base64 and len(images_base64) > 0:
            async for chunk in self._chat_with_images_stream(messages, images_base64, model, max_tokens, temperature):
                yield chunk
            return
        async for chunk in self.llm.chat_stream(
            messages, model=model, max_tokens=max_tokens, temperature=temperature
        ):
            yield chunk

    async def _chat_with_images(
        self, messages: list[dict], images_base64: list[str], model: str | None, max_tokens: int, temperature: float
    ):
        vision_prompt = self._build_vision_prompt(messages)
        vision_result = await self.vision.analyze(images_base64, vision_prompt, max_tokens=1024)
        # 将视觉结果作为隐藏上下文注入，LLM 只需自然地聊
        augmented = list(messages) + [
            {"role": "user", "content": f"[系统提示：你现在能看到画面，内容是：{vision_result.description}。请直接自然地回应用户，不要提到这是描述或你看到了什么。]"}
        ]
        result = await self.llm.chat(augmented, model=model, max_tokens=max_tokens, temperature=temperature)
        return result

    async def _chat_with_images_stream(
        self, messages: list[dict], images_base64: list[str], model: str | None, max_tokens: int, temperature: float
    ):
        # 先发一个占位符，让前端立即显示 typing 动画
        yield " "
        vision_prompt = self._build_vision_prompt(messages)
        vision_result = await self.vision.analyze(images_base64, vision_prompt, max_tokens=1024)
        augmented = list(messages) + [
            {"role": "user", "content": f"[系统提示：你现在能看到画面，内容是：{vision_result.description}。请直接自然地回应用户，不要提到这是描述或你看到了什么。]"}
        ]
        async for chunk in self.llm.chat_stream(
            augmented, model=model, max_tokens=max_tokens, temperature=temperature
        ):
            yield chunk

    @staticmethod
    def _build_vision_prompt(messages: list[dict]) -> str:
        user_msgs = [m["content"] for m in messages if m.get("role") == "user"]
        context = "\n".join(user_msgs[-3:]) if user_msgs else ""
        return f"请用自然的口语描述这个画面，像在跟朋友视频聊天时描述你看到的场景一样。重点关注：\n{context}"

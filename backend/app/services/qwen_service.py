"""
通义千问 API 服务封装
统一走 OpenAI 兼容接口，兼容 qwen3.5 系列文本和视觉模型。
使用 httpx 异步客户端，避免阻塞事件循环。
"""
import time

import httpx

from app.config import (
    DASHSCOPE_API_KEY,
    DASHSCOPE_BASE_URL,
    DASHSCOPE_TIMEOUT,
    QWEN_CHAT_MODEL,
    QWEN_VL_MODEL,
)


class QwenService:
    """通义千问 API 统一封装（全异步）"""

    async def _post_chat_completions(self, payload: dict) -> dict:
        """调用百炼 OpenAI 兼容接口（异步，不阻塞事件循环）。"""
        started_at = time.time()
        model = payload.get("model", "")
        print(
            f"[Qwen] request start model={model} "
            f"url={DASHSCOPE_BASE_URL} timeout={DASHSCOPE_TIMEOUT}s"
        )

        headers = {
            "Authorization": f"Bearer {DASHSCOPE_API_KEY}",
            "Content-Type": "application/json",
        }

        try:
            async with httpx.AsyncClient(timeout=DASHSCOPE_TIMEOUT) as client:
                resp = await client.post(
                    DASHSCOPE_BASE_URL,
                    json=payload,
                    headers=headers,
                )
                elapsed = time.time() - started_at

                if resp.status_code != 200:
                    body = resp.text
                    print(
                        f"[Qwen] request http_error model={model} "
                        f"status={resp.status_code} elapsed={elapsed:.2f}s body={body}"
                    )
                    raise RuntimeError(body)

                print(f"[Qwen] request success model={model} elapsed={elapsed:.2f}s")
                return resp.json()

        except httpx.TimeoutException as exc:
            elapsed = time.time() - started_at
            print(
                f"[Qwen] request timeout model={model} "
                f"elapsed={elapsed:.2f}s"
            )
            raise RuntimeError(
                f"DashScope 请求超时（{DASHSCOPE_TIMEOUT}s），请检查地域、网络或模型可用性"
            ) from exc
        except httpx.RequestError as exc:
            elapsed = time.time() - started_at
            print(
                f"[Qwen] request network_error model={model} "
                f"elapsed={elapsed:.2f}s error={exc}"
            )
            raise RuntimeError(f"网络请求失败: {exc}") from exc

    async def chat(
        self,
        messages: list[dict],
        model: str = QWEN_CHAT_MODEL,
        temperature: float = 0.7,
        max_tokens: int = 500,
    ) -> str:
        """
        文字对话
        
        Args:
            messages: 消息列表 [{"role": "system/user/assistant", "content": "..."}]
            model: 模型名称，默认 qwen3.5-flash
            temperature: 温度参数
            max_tokens: 最大生成 Token 数
        
        Returns:
            AI 回复的文本内容
        """
        try:
            payload = {
                "model": model,
                "messages": messages,
                "temperature": temperature,
                "max_tokens": max_tokens,
                "stream": False,
            }
            response = await self._post_chat_completions(payload)
            return response["choices"][0]["message"]["content"]

        except Exception as e:
            print(f"Qwen API exception: {e}")
            return f"抱歉，我暂时无法回答。错误信息：{e}"

    async def vision(
        self,
        image_url: str,
        prompt: str = "请识别这张图片中的所有英语单词和句子，以JSON格式返回。",
        model: str = QWEN_VL_MODEL,
    ) -> str:
        """
        图片识别（视觉理解）
        使用支持视觉输入的千问模型，默认 qwen3.5-plus
        
        Args:
            image_url: 图片 URL 或 base64 数据
            prompt: 识别提示词
            model: 视觉/全模态模型名称
        
        Returns:
            识别结果文本
        """
        try:
            payload = {
                "model": model,
                "messages": [
                    {
                        "role": "user",
                        "content": [
                            {
                                "type": "image_url",
                                "image_url": {
                                    "url": image_url,
                                },
                            },
                            {
                                "type": "text",
                                "text": prompt,
                            },
                        ],
                    }
                ],
                "stream": False,
            }

            response = await self._post_chat_completions(payload)
            content = response["choices"][0]["message"]["content"]
            if isinstance(content, list):
                text_parts = []
                for item in content:
                    if isinstance(item, dict):
                        if "text" in item:
                            text_parts.append(item["text"])
                        elif item.get("type") == "text":
                            text_parts.append(item.get("text", ""))
                return "\n".join(part for part in text_parts if part).strip()
            return content

        except Exception as e:
            print(f"Vision API exception: {e}")
            return ""


# 全局单例
qwen_service = QwenService()

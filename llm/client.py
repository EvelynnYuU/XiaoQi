"""简化版LLM客户端"""

import json
from typing import List, Dict, Any, Optional
from openai import AsyncOpenAI


class SimpleLLMClient:
    """简化的LLM客户端"""

    def __init__(self, api_key: str, model: str = "gpt-3.5-turbo", base_url: str = None):
        """
        初始化LLM客户端

        Args:
            api_key: OpenAI API密钥
            model: 使用的模型名称
            base_url: API基础URL（可选，用于自定义端点）
        """
        self.client = AsyncOpenAI(
            api_key=api_key,
            base_url=base_url
        )
        self.model = model

    async def chat(self, messages: List[Dict[str, Any]], temperature: float = 0.7) -> str:
        """
        发送聊天请求

        Args:
            messages: 消息列表
            temperature: 温度参数

        Returns:
            LLM响应内容
        """
        try:
            response = await self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=temperature
            )
            return response.choices[0].message.content
        except Exception as e:
            raise Exception(f"LLM请求失败: {str(e)}")

    async def chat_with_tools(
        self,
        messages: List[Dict[str, Any]],
        tools: List[Dict[str, Any]],
        tool_choice: str = "auto",
        temperature: float = 0.7
    ) -> Dict[str, Any]:
        """
        发送带工具调用的聊天请求

        Args:
            messages: 消息列表
            tools: 工具定义列表
            tool_choice: 工具选择策略
            temperature: 温度参数

        Returns:
            LLM响应消息
        """
        try:
            response = await self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                tools=tools,
                tool_choice=tool_choice,
                temperature=temperature
            )

            message = response.choices[0].message

            # 转换为标准格式
            result = {
                "content": message.content,
                "tool_calls": []
            }

            if message.tool_calls:
                for tool_call in message.tool_calls:
                    result["tool_calls"].append({
                        "id": tool_call.id,
                        "type": tool_call.type,
                        "function": {
                            "name": tool_call.function.name,
                            "arguments": tool_call.function.arguments
                        }
                    })

            return result

        except Exception as e:
            raise Exception(f"带工具的LLM请求失败: {str(e)}")

    async def ask_system(self, system_prompt: str, user_prompt: str) -> str:
        """
        发送系统提示和用户提示的简单请求

        Args:
            system_prompt: 系统提示
            user_prompt: 用户提示

        Returns:
            LLM响应
        """
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ]
        return await self.chat(messages)

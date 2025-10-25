"""
语音交互Agent模块。

该模块整合了ASR（自动语音识别）和LLM能力，
实现了完整的语音交互功能。
"""

from __future__ import annotations

import asyncio
import os
import tempfile
from pathlib import Path
from typing import List, Optional

from langchain.tools import BaseTool

from app.config_loader import AppSettings, load_config
from app.core_agent import BaseToolProvider, LangChainToolAgent
from app.llm import create_chat_model
from app.providers.asr_provider import ASRToolProvider
from app.providers.mcp import MCPToolProvider


class VoiceToolProvider(BaseToolProvider):
    """
    语音工具提供者。
    
    该类组合了ASR工具和MCP工具，为语音交互Agent
    提供统一的工具接口。
    
    Attributes:
        asr_provider: ASR工具提供者（处理语音转文本）
        mcp_provider: MCP工具提供者（提供浏览器自动化等工具）
    """

    def __init__(self, asr_provider: ASRToolProvider, mcp_provider: MCPToolProvider):
        """
        初始化语音工具提供者。
        
        Args:
            asr_provider: ASR工具提供者实例
            mcp_provider: MCP工具提供者实例
        """
        self.asr_provider = asr_provider
        self.mcp_provider = mcp_provider

    async def setup(self) -> None:
        """
        设置两个提供者。
        
        同时初始化ASR和MCP提供者。
        """
        await self.asr_provider.setup()
        await self.mcp_provider.setup()

    def get_tools(self) -> List[BaseTool]:
        """
        获取所有可用工具。
        
        Returns:
            包含ASR工具和MCP工具的列表
        """
        tools = []
        # 添加ASR工具
        tools.extend(self.asr_provider.get_tools())
        # 添加MCP工具
        tools.extend(self.mcp_provider.get_tools())
        return tools

    def get_tool(self, name: str) -> Optional[BaseTool]:
        """
        根据名称获取工具。
        
        Args:
            name: 工具名称
            
        Returns:
            匹配的工具实例，如果不存在则返回None
        """
        # 首先检查ASR工具
        asr_tool = self.asr_provider.get_tool(name)
        if asr_tool:
            return asr_tool

        # 然后检查MCP工具
        return self.mcp_provider.get_tool(name)

    async def aclose(self) -> None:
        """
        关闭两个提供者。
        
        清理ASR和MCP提供者的资源。
        """
        await self.asr_provider.aclose()
        await self.mcp_provider.aclose()


class VoiceInteractionAgent:
    """
    语音交互Agent。
    
    该Agent整合了ASR（自动语音识别）和LLM功能，
    能够处理语音输入并通过LLM进行智能响应。
    
    主要功能：
    1. 将语音转换为文本（通过ASR）
    2. 使用豆包LLM处理文本指令
    3. 支持MCP工具调用（浏览器自动化等）
    4. 返回自然语言响应
    
    Attributes:
        settings: 应用配置
        asr_provider: ASR工具提供者
        mcp_provider: MCP工具提供者
        llm: 大语言模型实例
        agent: LangChain工具Agent
    """

    def __init__(
        self,
        settings: Optional[AppSettings] = None,
        *,
        config_file: Optional[str] = None,
    ) -> None:
        """
        初始化语音交互Agent。
        
        Args:
            settings: 应用设置（可选）
            config_file: 配置文件路径（可选）
        """
        # 加载配置
        config_path = None if config_file is None else Path(config_file)
        self.settings = settings or load_config(config_path)

        # 创建ASR提供者用于语音转文本
        self.asr_provider = ASRToolProvider(self.settings)

        # 创建MCP提供者用于额外工具（浏览器自动化等）
        self.mcp_provider = MCPToolProvider(
            self.settings.mcp, 
            root_dir=Path(__file__).parent.parent.parent
        )

        # 创建LLM实例（豆包大模型）
        self.llm = create_chat_model(
            self.settings.llm, 
            temperature=self.settings.agent.temperature
        )

        # 创建主Agent，整合ASR和MCP工具
        self.agent = LangChainToolAgent(
            llm=self.llm,
            system_prompt=self._create_voice_system_prompt(),
            tool_provider=VoiceToolProvider(self.asr_provider, self.mcp_provider),
            max_tool_iterations=self.settings.agent.max_tool_iterations,
        )

    def _create_voice_system_prompt(self) -> str:
        """
        创建语音交互的系统提示词。
        
        定义Agent的角色和行为规范。
        
        Returns:
            系统提示词字符串
        """
        return """你是一个支持语音交互的AI助手，能够理解语音指令并自然地回应。

当你收到语音输入时，你应该：
1. 确认用户的语音指令
2. 如果需要，使用可用工具处理请求
3. 提供清晰、简洁的响应
4. 保持对话式和自然的回应风格

可用工具包括：
- speech_to_text: 将音频文件转换为文本（处理语音输入）
- MCP工具: 浏览器自动化、系统交互等功能

当任务需要外部信息或操作时，请使用工具，然后总结结果并回复用户。"""

    async def setup(self) -> None:
        """
        设置语音Agent。
        
        初始化Agent及其依赖的提供者。
        """
        await self.agent.setup()

    async def process_voice_input(self, audio_path: str, audio_format: str = "mp3") -> str:
        """
        处理语音输入并返回LLM响应。
        
        该方法执行完整的语音交互流程：
        1. 使用ASR将音频转换为文本
        2. 将文本发送给LLM处理
        3. 返回LLM的响应
        
        Args:
            audio_path: 音频文件路径
            audio_format: 音频格式，默认为mp3
            
        Returns:
            LLM的响应文本
        """
        try:
            # 首先转录音频
            transcription = self.asr_provider.transcribe_audio(audio_path, audio_format)

            # 检查转录是否成功
            if not transcription or transcription.startswith("ASR"):
                return f"抱歉，我无法识别您的语音内容。错误信息: {transcription}"

            # 显示识别结果
            print(f"语音识别结果: {transcription}")

            # 将转录文本发送给LLM处理
            response = await self.agent.arun(transcription)

            return response

        except Exception as e:
            return f"语音处理过程中出现错误: {e}"

    def transcribe_audio(self, audio_path: str, format: str = "mp3") -> str:
        """
        转录音频文件。
        
        Args:
            audio_path: 音频文件路径
            format: 音频格式
            
        Returns:
            转录的文本
        """
        return self.asr_provider.transcribe_audio(audio_path, format)

    async def aclose(self) -> None:
        """
        关闭语音Agent。
        
        清理Agent和相关资源。
        """
        await self.agent.aclose()

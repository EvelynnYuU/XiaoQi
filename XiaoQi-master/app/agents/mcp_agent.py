"""
LangChain MCP Agent模块。

该模块实现了连接MCP（模型上下文协议）工具的LangChain Agent。
"""

from __future__ import annotations

from pathlib import Path
from typing import Optional

from app.config_loader import AppSettings, load_config
from app.config_loader.loader import ROOT_DIR
from app.core_agent import LangChainToolAgent
from app.llm import create_chat_model
from app.providers.mcp import MCPToolProvider


class LangChainMCPAgent:
    """
    LangChain MCP Agent。
    
    该Agent将LLM、MCP工具提供者和核心逻辑连接在一起，
    提供基于MCP协议的自动化功能。
    
    主要功能：
    - 连接MCP服务器（如chrome-devtools-mcp）
    - 使用LLM理解用户意图
    - 调用MCP工具执行操作
    - 返回执行结果
    
    Attributes:
        settings: 应用配置
        tool_provider: MCP工具提供者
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
        初始化LangChain MCP Agent。
        
        Args:
            settings: 应用设置（可选）
            config_file: 配置文件路径（可选）
        """
        # 加载配置
        config_path = None if config_file is None else Path(config_file)
        self.settings = settings or load_config(config_path)

        # 创建MCP工具提供者
        self.tool_provider = MCPToolProvider(self.settings.mcp, root_dir=ROOT_DIR)
        
        # 创建LLM实例
        self.llm = create_chat_model(
            self.settings.llm, temperature=self.settings.agent.temperature
        )
        
        # 创建核心Agent
        self.agent = LangChainToolAgent(
            llm=self.llm,
            system_prompt=self.settings.agent.system_prompt,
            tool_provider=self.tool_provider,
            max_tool_iterations=self.settings.agent.max_tool_iterations,
        )

    async def setup(self) -> None:
        """
        设置Agent。
        
        初始化MCP连接和工具绑定。
        """
        await self.agent.setup()

    async def arun(self, user_input: str) -> str:
        """
        运行Agent处理用户输入。
        
        Args:
            user_input: 用户输入的文本
            
        Returns:
            Agent的响应
        """
        return await self.agent.arun(user_input)

    async def aclose(self) -> None:
        """
        关闭Agent。
        
        清理MCP连接和其他资源。
        """
        await self.agent.aclose()

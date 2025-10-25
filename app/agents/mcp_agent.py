"""LangChain agent that connects to tools exposed via MCP."""

from __future__ import annotations

from pathlib import Path
from typing import Optional

from app.config_loader import AppSettings, load_config
from app.config_loader.loader import ROOT_DIR
from app.core_agent import LangChainToolAgent
from app.llm import create_chat_model
from app.providers.mcp import MCPToolProvider


class LangChainMCPAgent:
    """High-level agent that wires together LLM, MCP tool provider, and core logic."""

    def __init__(
        self,
        settings: Optional[AppSettings] = None,
        *,
        config_file: Optional[str] = None,
    ) -> None:
        config_path = None if config_file is None else Path(config_file)
        self.settings = settings or load_config(config_path)

        self.tool_provider = MCPToolProvider(self.settings.mcp, root_dir=ROOT_DIR)
        self.llm = create_chat_model(
            self.settings.llm, temperature=self.settings.agent.temperature
        )
        self.agent = LangChainToolAgent(
            llm=self.llm,
            system_prompt=self.settings.agent.system_prompt,
            tool_provider=self.tool_provider,
            max_tool_iterations=self.settings.agent.max_tool_iterations,
        )

    async def setup(self) -> None:
        await self.agent.setup()

    async def arun(self, user_input: str) -> str:
        return await self.agent.arun(user_input)

    async def aclose(self) -> None:
        await self.agent.aclose()

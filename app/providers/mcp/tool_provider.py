"""Tool provider that exposes MCP tools to LangChain."""

from __future__ import annotations

from pathlib import Path
from typing import Dict, List, Optional, Type

from langchain.tools import BaseTool
from pydantic import BaseModel

from app.config_loader.models import MCPSettings
from app.core_agent import BaseToolProvider
from app.providers.mcp.client import MCPProcessClient
from app.providers.mcp.schema_utils import build_args_model


class MCPStructuredTool(BaseTool):
    """LangChain tool wrapper forwarding calls to an MCP server."""

    args_schema: Type[BaseModel]
    description: str
    name: str

    def __init__(
        self,
        *,
        mcp_client: MCPProcessClient,
        tool_name: str,
        description: str,
        args_schema: Type[BaseModel],
    ):
        super().__init__(name=tool_name, description=description, args_schema=args_schema)
        self._mcp_client = mcp_client
        self._tool_name = tool_name

    def _run(self, **kwargs: Dict) -> str:
        raise RuntimeError("MCP tools must be awaited; use async execution.")

    async def _arun(self, **kwargs: Dict) -> str:
        return await self._mcp_client.call_tool(self._tool_name, kwargs)


class MCPToolProvider(BaseToolProvider):
    """Provide LangChain tools backed by an MCP server."""

    def __init__(self, settings: MCPSettings, *, root_dir: Path):
        self.settings = settings
        self.root_dir = root_dir
        self.client = MCPProcessClient(settings, root_dir=root_dir)
        self._tools: List[MCPStructuredTool] = []
        self._tool_map: Dict[str, MCPStructuredTool] = {}
        self._setup_error: Optional[str] = None

    async def setup(self) -> None:
        if self._tools:
            return

        try:
            await self.client.connect()
            server_tools = await self.client.list_tools()
        except Exception as exc:
            self._setup_error = (
                f"Failed to connect to MCP server '{self.settings.default_server or self.settings.command}': {exc}"
            )
            self._tools = []
            self._tool_map = {}
            return

        tools: List[MCPStructuredTool] = []
        for tool in server_tools:
            args_model = build_args_model(tool.name, tool.inputSchema)
            description = tool.description or f"MCP tool {tool.name}"
            wrapper = MCPStructuredTool(
                mcp_client=self.client,
                tool_name=tool.name,
                description=description,
                args_schema=args_model,
            )
            tools.append(wrapper)

        self._tools = tools
        self._tool_map = {tool.name: tool for tool in tools}

    def get_tools(self) -> List[BaseTool]:
        return list(self._tools)

    def get_tool(self, name: str) -> Optional[BaseTool]:
        return self._tool_map.get(name)

    async def aclose(self) -> None:
        await self.client.disconnect()
        self._tools = []
        self._tool_map = {}
        self._setup_error = None

    @property
    def setup_error(self) -> Optional[str]:
        return self._setup_error

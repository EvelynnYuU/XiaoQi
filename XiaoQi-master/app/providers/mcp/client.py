"""Async MCP client that launches a server via `npx` and exposes helper methods."""

from __future__ import annotations

from contextlib import AsyncExitStack
from pathlib import Path
from typing import Dict, List, Optional

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from mcp.types import CallToolResult, ListToolsResult, TextContent, Tool

from app.config_loader.models import MCPSettings


class MCPProcessClient:
    """Launches an MCP server process and exposes tool introspection."""

    def __init__(self, settings: MCPSettings, *, root_dir: Path):
        self.settings = settings
        self.root_dir = root_dir
        self._exit_stack: Optional[AsyncExitStack] = None
        self._session: Optional[ClientSession] = None

    @property
    def session(self) -> ClientSession:
        if not self._session:
            raise RuntimeError("MCP client has not been connected yet.")
        return self._session

    async def connect(self) -> None:
        """Start the MCP process with stdio transport and initialise the session."""
        if self._exit_stack:
            return

        command, args = self.settings.resolve_launch(self.root_dir)
        self._exit_stack = AsyncExitStack()
        params = StdioServerParameters(command=command, args=args)
        stdio = await self._exit_stack.enter_async_context(stdio_client(params))
        read, write = stdio
        self._session = await self._exit_stack.enter_async_context(
            ClientSession(read, write)
        )
        await self._session.initialize()

    async def list_tools(self) -> List[Tool]:
        """Return available tools from the connected MCP server."""
        result: ListToolsResult = await self.session.list_tools()
        return list(result.tools)

    async def call_tool(self, name: str, arguments: Dict) -> str:
        """Invoke a tool and return concatenated text output."""
        response: CallToolResult = await self.session.call_tool(name, arguments)
        outputs = []
        for item in response.content:
            if isinstance(item, TextContent):
                outputs.append(item.text)
        return "\n".join(outputs).strip()

    async def disconnect(self) -> None:
        """Terminate the MCP session and process."""
        if self._exit_stack:
            try:
                await self._exit_stack.aclose()
            finally:
                self._exit_stack = None
                self._session = None

"""Common tool provider utilities."""

from __future__ import annotations

from typing import List, Optional

from langchain.tools import BaseTool

from app.core_agent import BaseToolProvider


class NullToolProvider(BaseToolProvider):
    """Tool provider that intentionally exposes no tools."""

    async def setup(self) -> None:  # pragma: no cover - nothing to prepare
        return

    def get_tools(self) -> List[BaseTool]:
        return []

    def get_tool(self, name: str) -> Optional[BaseTool]:
        return None

    async def aclose(self) -> None:  # pragma: no cover - nothing to close
        return


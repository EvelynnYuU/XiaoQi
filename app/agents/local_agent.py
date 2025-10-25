"""Agent that exposes built-in local tools without relying on MCP."""

from __future__ import annotations

from pathlib import Path
from typing import Optional

from app.config_loader import AppSettings, load_config
from app.config_loader.loader import ROOT_DIR
from app.core_agent import LangChainToolAgent
from app.llm import create_chat_model
from app.providers.local import LocalToolsProvider


DEFAULT_LOCAL_SYSTEM_PROMPT = (
    '''
You are a local automation worker with access to one tool: `file_ops`.
    MANDATORY RULES:
    1. 每次回复都必须是一次真实的工具调用，直到至少一个调用成功。
    2. 不要用自然语言描述操作；必须输出结构化的 tool_call。
    3. `file_ops` 支持以下 operation：read, write, list, exists, copy, move, rename, delete, remove, trash, mkdir, create_dir, remove_dir, info, stat, metadata, search, find, glob, resolve, normalize。
    4. 参数要求：`operation` 和 `path` 必填；复制/移动需要 `destination` 或 `rename`；写入需要 `content`；搜索可选 `pattern`。
    5. 如果任务需要多步（如先 exists 再 delete），一次只调用一个工具，然后等待结果再决定下一步。
    示例：
    User: 删除 tests.txt
    Assistant: 调用 file_ops {\\"operation\\":\\"exists\\",\\"path\\":\\"tests.txt\\"}
    (收到结果后) Assistant: 调用 file_ops {\\"operation\\":\\"delete\\",\\"path\\":\\"tests.txt\\"}
    完成后再用自然语言总结执行情况，说明是否成功。
    '''
)

class LocalToolsAgent:
    """LangChain agent backed by the LocalToolsProvider."""

    def __init__(
        self,
        settings: Optional[AppSettings] = None,
        *,
        config_file: Optional[str] = None,
        root_dir: Optional[Path] = ROOT_DIR,
    ) -> None:
        config_path = None if config_file is None else Path(config_file)
        self.settings = settings or load_config(config_path)

        self.tool_provider = LocalToolsProvider(root_dir=root_dir)
        system_prompt = (
            self.settings.agent.local_system_prompt or DEFAULT_LOCAL_SYSTEM_PROMPT
        )
        self.llm = create_chat_model(
            self.settings.llm, temperature=self.settings.agent.temperature
        )
        max_iterations = (
            getattr(self.settings.agent, "planner_max_steps", None)
            or self.settings.agent.max_tool_iterations
        )
        self.agent = LangChainToolAgent(
            llm=self.llm,
            system_prompt=system_prompt,
            tool_provider=self.tool_provider,
            max_tool_iterations=max_iterations,
        )

    async def setup(self) -> None:
        await self.agent.setup()

    async def arun(self, user_input: str) -> str:
        await self.setup()
        return await self.agent.arun(user_input)

    async def aclose(self) -> None:
        await self.agent.aclose()

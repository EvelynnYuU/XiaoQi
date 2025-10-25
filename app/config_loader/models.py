"""Pydantic models representing agent configuration."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Dict, List, Optional, Tuple

from pydantic import BaseModel, Field


class AgentSettings(BaseModel):
    """Natural language instructions for the general agent."""

    system_prompt: str = Field(
        default=(
            "You are an MCP automation worker. For every user request you must "
            "invoke at least one MCP tool before giving the final answer. After "
            "the tool completes, provide a concise summary of the outcome. If no "
            "tool is appropriate, explain why before asking for clarification."
        )
    )
    local_system_prompt: Optional[str] = Field(
        default=None,
        description=(
            "Optional override used by LocalToolsAgent so it can describe local "
            "tools instead of the MCP-focused default prompt."
        ),
    )
    planner_prompt: Optional[str] = Field(default=None)
    executor_prompt: Optional[str] = Field(default=None)
    planner_max_steps: int = Field(default=6, ge=1, le=20)
    planner_action_delay: float = Field(default=1.0, ge=0.0, description="Seconds to wait between planner-issued tool actions.")
    temperature: Optional[float] = Field(
        default=None,
        description="Optional override for the chat model temperature.",
    )
    max_tool_iterations: int = Field(
        default=5,
        ge=1,
        le=20,
        description="Maximum tool invocation loops per turn for the worker agent.",
    )


class LLMSettings(BaseModel):
    """Parameters for the underlying chat model."""

    model: str = Field(default="gpt-4o-mini")
    base_url: Optional[str] = Field(default=None)
    api_key: Optional[str] = Field(default=None)


class MCPServerSettings(BaseModel):
    """Definition of a single MCP server target."""

    command: str
    args: List[str] = Field(default_factory=list)


class MCPSettings(BaseModel):
    """Settings required to launch and connect to an MCP server."""

    command: Optional[str] = Field(default=None)
    args: List[str] = Field(default_factory=list)
    config_file: Optional[str] = Field(default=None)
    default_server: Optional[str] = Field(default=None)
    servers: Dict[str, MCPServerSettings] = Field(default_factory=dict)
    # Chrome DevTools MCP specific options
    browser_url: Optional[str] = Field(default=None)
    ws_endpoint: Optional[str] = Field(default=None)
    ws_headers: Optional[Dict[str, str]] = Field(default=None)
    headless: Optional[bool] = Field(default=False)
    executable_path: Optional[str] = Field(default=None)
    isolated: Optional[bool] = Field(default=None)
    channel: Optional[str] = Field(default=None)
    log_file: Optional[str] = Field(default=None)
    viewport: Optional[str] = Field(default=None)
    proxy_server: Optional[str] = Field(default=None)
    accept_insecure_certs: Optional[bool] = Field(default=None)
    chrome_args: List[str] = Field(default_factory=list)
    category_emulation: Optional[bool] = Field(default=None)
    category_performance: Optional[bool] = Field(default=None)
    category_network: Optional[bool] = Field(default=None)

    def resolve_launch(self, root_dir: Path) -> Tuple[str, List[str]]:
        """Return the command/args pair that should be used to launch MCP."""
        if self.servers:
            server_id = self.default_server
            if server_id and server_id in self.servers:
                server = self.servers[server_id]
            else:
                server = next(iter(self.servers.values()))
            command, args = server.command, list(server.args)
        else:
            if not self.command:
                raise ValueError(
                    "MCP command is not configured. Set mcp.command or provide servers."
                )
            command, args = self.command, list(self.args or [])

        args = self._apply_chrome_options(command, args)
        return command, args

    def resolve_config_path(self, root_dir: Path) -> Optional[Path]:
        """Resolve the absolute path to the MCP JSON config if it exists."""
        if not self.config_file:
            return None

        path = Path(self.config_file)
        if not path.is_absolute():
            path = root_dir / path
        return path

    def _apply_chrome_options(self, command: str, args: List[str]) -> List[str]:
        """Append Chrome DevTools MCP CLI options when launching via npx."""
        if command != "npx" or not any("chrome-devtools-mcp" in part for part in args):
            return args

        if "--" in args:
            idx = args.index("--")
            fixed_args = args[: idx + 1]
            tail = args[idx + 1 :]
        else:
            fixed_args = args + ["--"]
            tail = []

        options: List[str] = tail[:]

        def add_option(flag: str, value: Optional[str]) -> None:
            if value is None or value == "":
                return
            options.append(f"{flag}={value}")

        def add_bool(flag: str, value: Optional[bool]) -> None:
            if value is None:
                return
            options.append(f"{flag}={'true' if value else 'false'}")

        add_option("--browserUrl", self.browser_url)
        add_option("--wsEndpoint", self.ws_endpoint)
        if self.ws_headers:
            add_option("--wsHeaders", json.dumps(self.ws_headers))
        add_bool("--headless", self.headless)
        add_option("--executablePath", self.executable_path)
        add_bool("--isolated", self.isolated)
        add_option("--channel", self.channel)
        add_option("--logFile", self.log_file)
        add_option("--viewport", self.viewport)
        add_option("--proxyServer", self.proxy_server)
        add_bool("--acceptInsecureCerts", self.accept_insecure_certs)
        add_bool("--categoryEmulation", self.category_emulation)
        add_bool("--categoryPerformance", self.category_performance)
        add_bool("--categoryNetwork", self.category_network)

        for chrome_arg in self.chrome_args:
            if chrome_arg:
                options.append(f"--chromeArg={chrome_arg}")

        return fixed_args + options


class AppSettings(BaseModel):
    """Top-level configuration object."""

    agent: AgentSettings = Field(default_factory=AgentSettings)
    llm: LLMSettings = Field(default_factory=LLMSettings)
    mcp: MCPSettings = Field(default_factory=MCPSettings)

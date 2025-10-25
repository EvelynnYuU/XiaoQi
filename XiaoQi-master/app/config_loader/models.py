"""
Pydantic配置模型。

该模块定义了表示Agent配置的Pydantic模型，
包括Agent设置、LLM设置和MCP设置。
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Dict, List, Optional, Tuple

from pydantic import BaseModel, Field


class AgentSettings(BaseModel):
    """
    Agent设置模型。
    
    定义Agent的行为参数和自然语言指令。
    
    Attributes:
        system_prompt: 系统提示词，定义Agent角色和行为
        planner_prompt: 规划器提示词（可选）
        executor_prompt: 执行器提示词（可选）
        planner_max_steps: 规划器最大步数
        planner_action_delay: 规划器动作之间的延迟（秒）
        temperature: LLM温度参数（可选）
        max_tool_iterations: 单轮最大工具调用次数
    """

    system_prompt: str = Field(
        default=(
            "你是一个MCP自动化工作者。对于每个用户请求，你必须在给出最终答案前"
            "至少调用一个MCP工具。工具完成后，提供简洁的结果总结。如果没有"
            "合适的工具，请在请求澄清前解释原因。"
        )
    )
    planner_prompt: Optional[str] = Field(default=None, description="规划器提示词覆盖（可选）")
    executor_prompt: Optional[str] = Field(default=None, description="执行器提示词覆盖（可选）")
    planner_max_steps: int = Field(
        default=6, 
        ge=1, 
        le=20, 
        description="规划器最大步数（1-20）"
    )
    planner_action_delay: float = Field(
        default=1.0, 
        ge=0.0, 
        description="规划器发出的工具动作之间等待的秒数"
    )
    temperature: Optional[float] = Field(
        default=None,
        description="聊天模型温度的可选覆盖值（0.0-2.0）",
    )
    max_tool_iterations: int = Field(
        default=5,
        ge=1,
        le=20,
        description="工作Agent每轮的最大工具调用循环次数",
    )


class LLMSettings(BaseModel):
    """
    LLM设置模型。
    
    定义底层聊天模型的参数。
    
    Attributes:
        model: 模型名称（如doubao-seed-1.6-thinking）
        base_url: API基础URL（可选）
        api_key: API密钥（可选）
    """

    model: str = Field(default="gpt-4o-mini", description="LLM模型名称")
    base_url: Optional[str] = Field(default=None, description="API基础URL")
    api_key: Optional[str] = Field(default=None, description="API密钥")


class MCPServerSettings(BaseModel):
    """
    单个MCP服务器目标的定义。
    
    Attributes:
        command: 启动命令（如npx）
        args: 命令参数列表
    """

    command: str = Field(..., description="MCP服务器启动命令")
    args: List[str] = Field(default_factory=list, description="命令行参数")


class MCPSettings(BaseModel):
    """
    MCP设置模型。
    
    定义启动和连接MCP服务器所需的所有设置，
    包括通用选项和Chrome DevTools特定选项。
    
    Attributes:
        command: MCP启动命令（可选）
        args: 命令行参数列表
        config_file: MCP JSON配置文件路径（可选）
        default_server: 默认使用的服务器ID（可选）
        servers: MCP服务器配置字典
        # 以下为Chrome DevTools MCP特定选项
        browser_url: Chrome调试URL
        ws_endpoint: WebSocket端点
        ws_headers: WebSocket请求头
        headless: 是否无头模式
        executable_path: Chrome可执行文件路径
        isolated: 是否隔离模式
        channel: Chrome通道（stable/beta/dev）
        log_file: 日志文件路径
        viewport: 视口大小
        proxy_server: 代理服务器
        accept_insecure_certs: 是否接受不安全证书
        chrome_args: Chrome启动参数
        category_emulation: 是否启用模拟类别
        category_performance: 是否启用性能类别
        category_network: 是否启用网络类别
    """

    command: Optional[str] = Field(default=None, description="MCP启动命令")
    args: List[str] = Field(default_factory=list, description="命令行参数")
    config_file: Optional[str] = Field(default=None, description="MCP JSON配置文件")
    default_server: Optional[str] = Field(default=None, description="默认服务器ID")
    servers: Dict[str, MCPServerSettings] = Field(default_factory=dict, description="MCP服务器配置")
    
    # Chrome DevTools MCP 特定选项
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


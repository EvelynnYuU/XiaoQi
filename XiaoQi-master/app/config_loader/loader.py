"""
配置加载逻辑模块。

该模块负责从TOML和JSON文件加载应用配置，
包括LLM设置、Agent设置和MCP服务器配置。
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Dict

import toml

from .models import AppSettings, MCPServerSettings


# 项目路径配置
PACKAGE_ROOT = Path(__file__).resolve().parent.parent  # app/目录
ROOT_DIR = PACKAGE_ROOT.parent                         # 项目根目录
CONFIG_DIR = (
    (PACKAGE_ROOT / "config") if (PACKAGE_ROOT / "config").exists() else (ROOT_DIR / "config")
)
DEFAULT_CONFIG_FILE = CONFIG_DIR / "config.toml"


def _load_mcp_servers(mcp_section: Dict[str, object]) -> Dict[str, MCPServerSettings]:
    """
    从可选的JSON文件加载MCP服务器配置。
    
    该函数读取TOML配置中指定的MCP JSON文件，
    解析并返回MCP服务器设置字典。
    
    Args:
        mcp_section: TOML配置中的MCP部分
        
    Returns:
        MCP服务器设置字典，键为服务器ID
    """
    # 获取配置文件路径
    config_file = mcp_section.get("config_file")
    if not config_file:
        return {}

    # 解析文件路径
    file_path = Path(str(config_file))
    if not file_path.is_absolute():
        file_path = ROOT_DIR / file_path

    # 检查文件是否存在
    if not file_path.exists():
        return {}

    # 读取JSON配置
    with file_path.open("r", encoding="utf-8") as f:
        data = json.load(f)

    # 解析服务器配置
    servers = {}
    for server_id, server_info in data.get("mcpServers", {}).items():
        if not isinstance(server_info, dict):
            continue
        command = server_info.get("command")
        args = server_info.get("args", [])
        if command:
            servers[server_id] = MCPServerSettings(
                command=command,
                args=list(args) if isinstance(args, list) else [],
            )
    return servers


def load_config(config_file: Path | None = None) -> AppSettings:
    """
    从TOML文件加载配置，如果文件不存在则使用默认值。
    
    该函数是配置加载的主入口，执行以下步骤：
    1. 读取TOML配置文件
    2. 加载MCP服务器配置（如果指定）
    3. 创建并返回AppSettings实例
    
    Args:
        config_file: 配置文件路径（可选），默认为config/config.toml
        
    Returns:
        AppSettings实例，包含所有配置项
    """
    # 使用指定的配置文件或默认文件
    file_path = config_file or DEFAULT_CONFIG_FILE
    data: Dict[str, object]
    
    # 读取TOML配置
    if file_path.exists():
        data = toml.loads(file_path.read_text(encoding="utf-8"))
    else:
        # 文件不存在时使用空字典（将使用默认值）
        data = {}

    # 处理MCP配置部分
    mcp_section = data.get("mcp", {})
    if isinstance(mcp_section, dict):
        # 从JSON文件加载MCP服务器
        servers = _load_mcp_servers(mcp_section)
        if servers:
            mcp_section["servers"] = servers
        data["mcp"] = mcp_section

    # 创建并返回配置对象
    return AppSettings(**data)

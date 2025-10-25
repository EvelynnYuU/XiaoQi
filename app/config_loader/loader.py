"""Configuration loading logic."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Dict

import toml

from .models import AppSettings, MCPServerSettings


PACKAGE_ROOT = Path(__file__).resolve().parent.parent
ROOT_DIR = PACKAGE_ROOT.parent
CONFIG_DIR = (
    (PACKAGE_ROOT / "config") if (PACKAGE_ROOT / "config").exists() else (ROOT_DIR / "config")
)
DEFAULT_CONFIG_FILE = CONFIG_DIR / "config.toml"


def _load_mcp_servers(mcp_section: Dict[str, object]) -> Dict[str, MCPServerSettings]:
    """Load MCP servers from an optional JSON file configured in TOML."""
    config_file = mcp_section.get("config_file")
    if not config_file:
        return {}

    file_path = Path(str(config_file))
    if not file_path.is_absolute():
        file_path = ROOT_DIR / file_path

    if not file_path.exists():
        return {}

    with file_path.open("r", encoding="utf-8") as f:
        data = json.load(f)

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
    """Load configuration from TOML, falling back to defaults."""
    file_path = config_file or DEFAULT_CONFIG_FILE
    data: Dict[str, object]
    if file_path.exists():
        data = toml.loads(file_path.read_text(encoding="utf-8"))
    else:
        data = {}

    mcp_section = data.get("mcp", {})
    if isinstance(mcp_section, dict):
        servers = _load_mcp_servers(mcp_section)
        if servers:
            mcp_section["servers"] = servers
        data["mcp"] = mcp_section

    return AppSettings(**data)

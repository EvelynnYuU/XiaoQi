"""工具配置"""

import os
from typing import Optional, Dict, Any, List
from .base import BaseConfig
from .toml_config import TOMLConfigLoader


class ToolConfig(BaseConfig):
    """工具配置"""

    enabled_tools: List[str] = []
    disabled_tools: List[str] = []
    tool_timeout: int = 30
    max_retries: int = 3
    retry_delay: float = 1.0
    windows_enabled: bool = True
    windows_safety_mode: bool = True
    windows_click_delay: float = 0.1
    windows_type_delay: float = 0.1
    file_max_size: int = 10 * 1024 * 1024  # 10MB
    file_allowed_extensions: List[str] = [".txt", ".py", ".json", ".md"]
    file_backup_enabled: bool = True

    def __init__(self, **data):
        # 设置默认值
        default_data = {
            "name": "tool_config",
            "description": "工具配置"
        }
        default_data.update(data)
        super().__init__(**default_data)

        # 从TOML配置加载
        toml_loader = TOMLConfigLoader()
        toml_data = toml_loader.get_tool_config()
        for key, value in toml_data.items():
            setattr(self, key, value)

    def load_from_env(self) -> Dict[str, Any]:
        """从环境变量加载配置"""
        return {
            "tool_timeout": int(self.get_env_var("TOOL_TIMEOUT", str(self.tool_timeout))),
            "max_retries": int(self.get_env_var("TOOL_MAX_RETRIES", str(self.max_retries))),
            "retry_delay": float(self.get_env_var("TOOL_RETRY_DELAY", str(self.retry_delay))),
            "windows_enabled": self.get_env_var("WINDOWS_TOOLS_ENABLED", "true").lower() == "true",
            "windows_safety_mode": self.get_env_var("WINDOWS_SAFETY_MODE", "true").lower() == "true",
            "windows_click_delay": float(self.get_env_var("WINDOWS_CLICK_DELAY", str(self.windows_click_delay))),
            "windows_type_delay": float(self.get_env_var("WINDOWS_TYPE_DELAY", str(self.windows_type_delay))),
            "file_max_size": int(self.get_env_var("FILE_MAX_SIZE", str(self.file_max_size))),
            "file_backup_enabled": self.get_env_var("FILE_BACKUP_ENABLED", "true").lower() == "true"
        }

    def load_from_file(self, file_path: str) -> Dict[str, Any]:
        """从文件加载配置"""
        import json
        with open(file_path, 'r', encoding='utf-8') as f:
            return json.load(f)

    def validate_config(self) -> bool:
        """验证配置有效性"""
        super().validate_config()

        if self.tool_timeout <= 0:
            raise ValueError("tool_timeout必须大于0")

        if self.max_retries < 0:
            raise ValueError("max_retries不能为负数")

        if self.retry_delay < 0:
            raise ValueError("retry_delay不能为负数")

        if self.windows_click_delay < 0:
            raise ValueError("windows_click_delay不能为负数")

        if self.windows_type_delay < 0:
            raise ValueError("windows_type_delay不能为负数")

        if self.file_max_size <= 0:
            raise ValueError("file_max_size必须大于0")

        return True

    def enable_tool(self, tool_name: str) -> None:
        """启用工具"""
        if tool_name not in self.enabled_tools:
            self.enabled_tools.append(tool_name)
        if tool_name in self.disabled_tools:
            self.disabled_tools.remove(tool_name)

    def disable_tool(self, tool_name: str) -> None:
        """禁用工具"""
        if tool_name not in self.disabled_tools:
            self.disabled_tools.append(tool_name)
        if tool_name in self.enabled_tools:
            self.enabled_tools.remove(tool_name)

    def is_tool_enabled(self, tool_name: str) -> bool:
        """检查工具是否启用"""
        # 检查Windows工具
        if tool_name.startswith("windows_") and not self.windows_enabled:
            return False

        # 检查禁用列表
        if tool_name in self.disabled_tools:
            return False

        # 检查启用列表
        if self.enabled_tools and tool_name not in self.enabled_tools:
            return False

        return True

    def get_windows_settings(self) -> Dict[str, Any]:
        """获取Windows工具设置"""
        return {
            "enabled": self.windows_enabled,
            "safety_mode": self.windows_safety_mode,
            "click_delay": self.windows_click_delay,
            "type_delay": self.windows_type_delay
        }

    def get_file_settings(self) -> Dict[str, Any]:
        """获取文件工具设置"""
        return {
            "max_size": self.file_max_size,
            "allowed_extensions": self.file_allowed_extensions,
            "backup_enabled": self.file_backup_enabled
        }

    def get_tool_settings(self) -> Dict[str, Any]:
        """获取工具设置"""
        return {
            "timeout": self.tool_timeout,
            "max_retries": self.max_retries,
            "retry_delay": self.retry_delay
        }

"""Agent配置"""

import os
from typing import Optional, Dict, Any, List
from .base import BaseConfig
from .toml_config import TOMLConfigLoader


class AgentConfig(BaseConfig):
    """Agent配置"""

    agent_name: str = "SimpleAgent"
    agent_description: str = "简化版AI助手"
    max_steps: int = 10
    max_memory: int = 50
    thinking_enabled: bool = True
    auto_terminate: bool = True
    verbose: bool = True
    debug: bool = False
    enabled_tools: List[str] = []
    disabled_tools: List[str] = []
    system_prompt_type: str = "basic_agent"
    custom_system_prompt: Optional[str] = None

    def __init__(self, **data):
        # 设置默认值
        default_data = {
            "name": "agent_config",
            "description": "Agent配置"
        }
        default_data.update(data)
        super().__init__(**default_data)

        # 从TOML配置加载
        toml_loader = TOMLConfigLoader()
        toml_data = toml_loader.get_agent_config()
        for key, value in toml_data.items():
            setattr(self, key, value)

    def load_from_env(self) -> Dict[str, Any]:
        """从环境变量加载配置"""
        return {
            "agent_name": self.get_env_var("AGENT_NAME", self.agent_name),
            "agent_description": self.get_env_var("AGENT_DESCRIPTION", self.agent_description),
            "max_steps": int(self.get_env_var("AGENT_MAX_STEPS", str(self.max_steps))),
            "max_memory": int(self.get_env_var("AGENT_MAX_MEMORY", str(self.max_memory))),
            "thinking_enabled": self.get_env_var("AGENT_THINKING", "true").lower() == "true",
            "auto_terminate": self.get_env_var("AGENT_AUTO_TERMINATE", "true").lower() == "true",
            "verbose": self.get_env_var("AGENT_VERBOSE", "true").lower() == "true",
            "debug": self.get_env_var("AGENT_DEBUG", "false").lower() == "true",
            "system_prompt_type": self.get_env_var("AGENT_SYSTEM_PROMPT_TYPE", self.system_prompt_type)
        }

    def load_from_file(self, file_path: str) -> Dict[str, Any]:
        """从文件加载配置"""
        import json
        with open(file_path, 'r', encoding='utf-8') as f:
            return json.load(f)

    def validate_config(self) -> bool:
        """验证配置有效性"""
        super().validate_config()

        if self.max_steps <= 0:
            raise ValueError("max_steps必须大于0")

        if self.max_memory <= 0:
            raise ValueError("max_memory必须大于0")

        if self.system_prompt_type not in ["basic_agent", "windows_agent", "task_planner"]:
            raise ValueError(f"无效的system_prompt_type: {self.system_prompt_type}")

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
        if self.enabled_tools and tool_name not in self.enabled_tools:
            return False
        if tool_name in self.disabled_tools:
            return False
        return True

    def get_agent_settings(self) -> Dict[str, Any]:
        """获取Agent设置"""
        return {
            "name": self.name,
            "description": self.description,
            "max_steps": self.max_steps,
            "max_memory": self.max_memory,
            "thinking_enabled": self.thinking_enabled,
            "auto_terminate": self.auto_terminate,
            "verbose": self.verbose,
            "debug": self.debug
        }

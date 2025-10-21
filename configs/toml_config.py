"""TOML配置加载器"""

import os
import toml
from pathlib import Path
from typing import Dict, Any, Optional
from .base import BaseConfig


class TOMLConfigLoader:
    """TOML配置加载器"""

    def __init__(self, config_file: str = "config.toml"):
        self.config_file = Path(config_file)
        self.config_data: Dict[str, Any] = {}
        self.load_config()

    def load_config(self) -> None:
        """加载TOML配置文件"""
        try:
            if self.config_file.exists():
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    self.config_data = toml.load(f)
            else:
                print(f"⚠️ 配置文件不存在: {self.config_file}")
                self.config_data = {}
        except Exception as e:
            print(f"❌ 加载配置文件失败: {e}")
            self.config_data = {}

    def get(self, key: str, default: Any = None) -> Any:
        """获取配置值，支持点号分隔的嵌套键"""
        keys = key.split('.')
        value = self.config_data

        try:
            for k in keys:
                value = value[k]
            return value
        except (KeyError, TypeError):
            return default

    def get_with_env_override(self, key: str, env_key: str = None, default: Any = None) -> Any:
        """获取配置值，环境变量优先"""
        # 首先检查环境变量
        if env_key:
            env_value = os.getenv(env_key)
            if env_value is not None:
                # 尝试转换类型
                try:
                    if isinstance(default, bool):
                        return env_value.lower() in ('true', '1', 'yes', 'on')
                    elif isinstance(default, int):
                        return int(env_value)
                    elif isinstance(default, float):
                        return float(env_value)
                    else:
                        return env_value
                except ValueError:
                    pass

        # 回退到配置文件
        return self.get(key, default)

    def get_llm_config(self) -> Dict[str, Any]:
        """获取LLM配置"""
        return {
            "model": self.get_with_env_override("llm.model", "OPENAI_MODEL", "gpt-3.5-turbo"),
            "api_key": self.get_with_env_override("llm.api_key", "OPENAI_API_KEY", ""),
            "base_url": self.get_with_env_override("llm.base_url", "OPENAI_BASE_URL", "https://api.openai.com/v1"),
            "max_tokens": self.get_with_env_override("llm.max_tokens", "OPENAI_MAX_TOKENS", 4096),
            "temperature": self.get_with_env_override("llm.temperature", "OPENAI_TEMPERATURE", 0.7),
            "timeout": self.get_with_env_override("llm.timeout", "OPENAI_TIMEOUT", 30),
            "max_retries": self.get_with_env_override("llm.max_retries", "OPENAI_MAX_RETRIES", 3),
            "retry_delay": self.get_with_env_override("llm.retry_delay", "OPENAI_RETRY_DELAY", 1.0)
        }

    def get_agent_config(self) -> Dict[str, Any]:
        """获取Agent配置"""
        return {
            "name": self.get_with_env_override("agent.name", "AGENT_NAME", "SimpleAgent"),
            "description": self.get_with_env_override("agent.description", "AGENT_DESCRIPTION", "简化版AI助手"),
            "max_steps": self.get_with_env_override("agent.max_steps", "AGENT_MAX_STEPS", 10),
            "max_memory": self.get_with_env_override("agent.max_memory", "AGENT_MAX_MEMORY", 50),
            "thinking_enabled": self.get_with_env_override("agent.thinking_enabled", "AGENT_THINKING", True),
            "auto_terminate": self.get_with_env_override("agent.auto_terminate", "AGENT_AUTO_TERMINATE", True),
            "verbose": self.get_with_env_override("agent.verbose", "AGENT_VERBOSE", True),
            "debug": self.get_with_env_override("agent.debug", "AGENT_DEBUG", False),
            "system_prompt_type": self.get_with_env_override("agent.system_prompt_type", "AGENT_SYSTEM_PROMPT_TYPE", "basic_agent"),
            "custom_system_prompt": self.get("agent.custom_system_prompt")
        }

    def get_tool_config(self) -> Dict[str, Any]:
        """获取工具配置"""
        return {
            "tool_timeout": self.get_with_env_override("tools.timeout", "TOOL_TIMEOUT", 30),
            "max_retries": self.get_with_env_override("tools.max_retries", "TOOL_MAX_RETRIES", 3),
            "retry_delay": self.get_with_env_override("tools.retry_delay", "TOOL_RETRY_DELAY", 1.0),
            "windows_enabled": self.get_with_env_override("tools.windows.enabled", "WINDOWS_TOOLS_ENABLED", True),
            "windows_safety_mode": self.get_with_env_override("tools.windows.safety_mode", "WINDOWS_SAFETY_MODE", True),
            "windows_click_delay": self.get_with_env_override("tools.windows.click_delay", "WINDOWS_CLICK_DELAY", 0.1),
            "windows_type_delay": self.get_with_env_override("tools.windows.type_delay", "WINDOWS_TYPE_DELAY", 0.1),
            "file_max_size": self.get_with_env_override("tools.file.max_size", "FILE_MAX_SIZE", 10485760),
            "file_allowed_extensions": self.get("tools.file.allowed_extensions", [".txt", ".py", ".json", ".md"]),
            "file_backup_enabled": self.get_with_env_override("tools.file.backup_enabled", "FILE_BACKUP_ENABLED", True)
        }

    def get_app_config(self) -> Dict[str, Any]:
        """获取应用配置"""
        return {
            "name": self.get_with_env_override("app.name", "APP_NAME", "SimpleAgent"),
            "version": self.get_with_env_override("app.version", "APP_VERSION", "1.0.0"),
            "debug": self.get_with_env_override("app.debug", "APP_DEBUG", False),
            "log_level": self.get_with_env_override("app.log_level", "LOG_LEVEL", "INFO"),
            "log_file": self.get("app.log_file")
        }

    def get_prompt_config(self) -> Dict[str, Any]:
        """获取提示词配置"""
        return {
            "default_system_prompt": self.get("prompts.default_system_prompt", "basic_agent"),
            "default_agent_prompt": self.get("prompts.default_agent_prompt", "thinking"),
            "system_prompts": self.get("prompts.system", {}),
            "agent_prompts": self.get("prompts.agent", {})
        }

    def save_config(self, output_file: str = None) -> None:
        """保存配置到TOML文件"""
        output_path = Path(output_file) if output_file else self.config_file

        try:
            with open(output_path, 'w', encoding='utf-8') as f:
                toml.dump(self.config_data, f)
            print(f"✅ 配置已保存到: {output_path}")
        except Exception as e:
            print(f"❌ 保存配置失败: {e}")

    def update_config(self, key: str, value: Any) -> None:
        """更新配置值"""
        keys = key.split('.')
        config = self.config_data

        # 导航到目标位置
        for k in keys[:-1]:
            if k not in config:
                config[k] = {}
            config = config[k]

        # 设置值
        config[keys[-1]] = value

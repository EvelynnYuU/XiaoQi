"""应用配置"""

import os
from typing import Optional, Dict, Any
from .base import BaseConfig, ConfigManager
from .llm_config import LLMConfig
from .agent_config import AgentConfig
from .tool_config import ToolConfig
from .toml_config import TOMLConfigLoader


class AppConfig(BaseConfig):
    """应用配置"""

    app_name: str = "SimpleAgent"
    app_version: str = "1.0.0"
    debug: bool = False
    log_level: str = "INFO"
    log_file: Optional[str] = None
    llm_config: LLMConfig = None
    agent_config: AgentConfig = None
    tool_config: ToolConfig = None

    def __init__(self, **data):
        # 设置默认值
        default_data = {
            "name": "app_config",
            "description": "应用主配置"
        }
        default_data.update(data)
        super().__init__(**default_data)

        # 从TOML配置加载应用配置
        toml_loader = TOMLConfigLoader()
        app_data = toml_loader.get_app_config()
        for key, value in app_data.items():
            setattr(self, key, value)

        # 子配置
        self.llm_config = LLMConfig()
        self.agent_config = AgentConfig()
        self.tool_config = ToolConfig()

    def load_from_env(self) -> Dict[str, Any]:
        """从环境变量加载配置"""
        return {
            "app_name": self.get_env_var("APP_NAME", self.app_name),
            "app_version": self.get_env_var("APP_VERSION", self.app_version),
            "debug": self.get_env_var("APP_DEBUG", "false").lower() == "true",
            "log_level": self.get_env_var("LOG_LEVEL", self.log_level),
            "log_file": self.get_env_var("LOG_FILE", self.log_file)
        }

    def load_from_file(self, file_path: str) -> Dict[str, Any]:
        """从文件加载配置"""
        import json
        with open(file_path, 'r', encoding='utf-8') as f:
            return json.load(f)

    def validate_config(self) -> bool:
        """验证配置有效性"""
        super().validate_config()

        # 验证子配置
        self.llm_config.validate_config()
        self.agent_config.validate_config()
        self.tool_config.validate_config()

        # 验证日志级别
        valid_log_levels = ["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"]
        if self.log_level not in valid_log_levels:
            raise ValueError(f"无效的日志级别: {self.log_level}")

        return True

    def get_all_configs(self) -> Dict[str, Any]:
        """获取所有配置"""
        return {
            "app": {
                "name": self.app_name,
                "version": self.app_version,
                "debug": self.debug,
                "log_level": self.log_level,
                "log_file": self.log_file
            },
            "llm": self.llm_config.model_dump(),
            "agent": self.agent_config.model_dump(),
            "tool": self.tool_config.model_dump()
        }

    def save_all_configs(self, output_dir: str = "configs") -> None:
        """保存所有配置到文件"""
        import json
        from pathlib import Path

        output_path = Path(output_dir)
        output_path.mkdir(exist_ok=True)

        # 保存主配置
        with open(output_path / "app_config.json", 'w', encoding='utf-8') as f:
            json.dump(self.get_all_configs(), f, indent=2, ensure_ascii=False)

        # 保存子配置
        self.llm_config.save_to_file(str(output_path / "llm_config.json"))
        self.agent_config.save_to_file(str(output_path / "agent_config.json"))
        self.tool_config.save_to_file(str(output_path / "tool_config.json"))

    def load_all_configs(self, config_dir: str = "configs") -> None:
        """从文件加载所有配置"""
        from pathlib import Path

        config_path = Path(config_dir)

        # 加载子配置
        if (config_path / "llm_config.json").exists():
            llm_data = self.llm_config.load_from_file(str(config_path / "llm_config.json"))
            for key, value in llm_data.items():
                setattr(self.llm_config, key, value)

        if (config_path / "agent_config.json").exists():
            agent_data = self.agent_config.load_from_file(str(config_path / "agent_config.json"))
            for key, value in agent_data.items():
                setattr(self.agent_config, key, value)

        if (config_path / "tool_config.json").exists():
            tool_data = self.tool_config.load_from_file(str(config_path / "tool_config.json"))
            for key, value in tool_data.items():
                setattr(self.tool_config, key, value)

    def get_config_manager(self) -> ConfigManager:
        """获取配置管理器"""
        manager = ConfigManager()
        manager.register_config("llm", self.llm_config)
        manager.register_config("agent", self.agent_config)
        manager.register_config("tool", self.tool_config)
        return manager

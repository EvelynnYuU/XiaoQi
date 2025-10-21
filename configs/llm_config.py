"""LLM配置"""

import os
from typing import Optional, Dict, Any
from .base import BaseConfig
from .toml_config import TOMLConfigLoader


class LLMConfig(BaseConfig):
    """LLM配置"""

    model: str = "gpt-3.5-turbo"
    api_key: str = ""
    base_url: str = "https://api.openai.com/v1"
    max_tokens: int = 4096
    temperature: float = 0.7
    timeout: int = 30
    max_retries: int = 3
    retry_delay: float = 1.0

    def __init__(self, **data):
        # 设置默认值
        default_data = {
            "name": "llm_config",
            "description": "LLM模型配置"
        }
        default_data.update(data)
        super().__init__(**default_data)

        # 从TOML配置加载
        toml_loader = TOMLConfigLoader()
        toml_data = toml_loader.get_llm_config()
        for key, value in toml_data.items():
            setattr(self, key, value)

    def load_from_env(self) -> Dict[str, Any]:
        """从环境变量加载配置"""
        return {
            "model": self.get_env_var("OPENAI_MODEL", self.model),
            "api_key": self.get_env_var("OPENAI_API_KEY", self.api_key, required=True),
            "base_url": self.get_env_var("OPENAI_BASE_URL", self.base_url),
            "max_tokens": int(self.get_env_var("OPENAI_MAX_TOKENS", str(self.max_tokens))),
            "temperature": float(self.get_env_var("OPENAI_TEMPERATURE", str(self.temperature))),
            "timeout": int(self.get_env_var("OPENAI_TIMEOUT", str(self.timeout))),
            "max_retries": int(self.get_env_var("OPENAI_MAX_RETRIES", str(self.max_retries))),
            "retry_delay": float(self.get_env_var("OPENAI_RETRY_DELAY", str(self.retry_delay)))
        }

    def load_from_file(self, file_path: str) -> Dict[str, Any]:
        """从文件加载配置"""
        import json
        with open(file_path, 'r', encoding='utf-8') as f:
            return json.load(f)

    def validate_config(self) -> bool:
        """验证配置有效性"""
        super().validate_config()

        if not self.api_key:
            raise ValueError("API密钥不能为空")

        if self.max_tokens <= 0:
            raise ValueError("max_tokens必须大于0")

        if not 0 <= self.temperature <= 2:
            raise ValueError("temperature必须在0-2之间")

        if self.timeout <= 0:
            raise ValueError("timeout必须大于0")

        return True

    def get_client_config(self) -> Dict[str, Any]:
        """获取客户端配置"""
        return {
            "api_key": self.api_key,
            "base_url": self.base_url,
            "timeout": self.timeout,
            "max_retries": self.max_retries
        }

    def get_completion_config(self) -> Dict[str, Any]:
        """获取完成配置"""
        return {
            "model": self.model,
            "max_tokens": self.max_tokens,
            "temperature": self.temperature
        }

"""配置基类"""

from abc import ABC, abstractmethod
from typing import Dict, Any, Optional, Union
from pydantic import BaseModel, Field
import os
import json
from pathlib import Path


class BaseConfig(BaseModel, ABC):
    """配置基类"""

    name: str
    description: str = ""
    version: str = "1.0.0"

    class Config:
        arbitrary_types_allowed = True

    @abstractmethod
    def load_from_env(self) -> Dict[str, Any]:
        """从环境变量加载配置"""
        pass

    @abstractmethod
    def load_from_file(self, file_path: str) -> Dict[str, Any]:
        """从文件加载配置"""
        pass

    def save_to_file(self, file_path: str) -> None:
        """保存配置到文件"""
        config_dict = self.model_dump()
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(config_dict, f, indent=2, ensure_ascii=False)

    def get_env_var(self, key: str, default: Any = None, required: bool = False) -> Any:
        """获取环境变量"""
        value = os.getenv(key, default)
        if required and value is None:
            raise ValueError(f"必需的环境变量 {key} 未设置")
        return value

    def validate_config(self) -> bool:
        """验证配置有效性"""
        try:
            # 基本验证
            if not self.name:
                raise ValueError("配置名称不能为空")

            # 子类可以重写此方法添加特定验证
            return True
        except Exception as e:
            raise ValueError(f"配置验证失败: {e}")


class ConfigManager:
    """配置管理器"""

    def __init__(self, config_dir: str = "configs"):
        self.config_dir = Path(config_dir)
        self.configs: Dict[str, BaseConfig] = {}

    def register_config(self, name: str, config: BaseConfig) -> None:
        """注册配置"""
        self.configs[name] = config

    def get_config(self, name: str) -> BaseConfig:
        """获取配置"""
        if name not in self.configs:
            raise ValueError(f"配置 {name} 不存在")
        return self.configs[name]

    def load_all_from_env(self) -> None:
        """从环境变量加载所有配置"""
        for name, config in self.configs.items():
            try:
                env_data = config.load_from_env()
                # 更新配置
                for key, value in env_data.items():
                    if hasattr(config, key):
                        setattr(config, key, value)
            except Exception as e:
                print(f"警告: 加载配置 {name} 失败: {e}")

    def save_all_to_file(self, output_dir: str = None) -> None:
        """保存所有配置到文件"""
        output_path = Path(output_dir) if output_dir else self.config_dir
        output_path.mkdir(exist_ok=True)

        for name, config in self.configs.items():
            file_path = output_path / f"{name}.json"
            config.save_to_file(str(file_path))

    def list_configs(self) -> list:
        """列出所有配置"""
        return list(self.configs.keys())

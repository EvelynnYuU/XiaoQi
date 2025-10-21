"""提示词基类"""

from abc import ABC, abstractmethod
from typing import Dict, Any, Optional
from pydantic import BaseModel


class BasePrompt(BaseModel, ABC):
    """提示词基类"""

    name: str
    description: str
    version: str = "1.0.0"

    @abstractmethod
    def get_prompt(self, **kwargs) -> str:
        """获取提示词内容"""
        pass

    def format_prompt(self, template: str, **kwargs) -> str:
        """格式化提示词模板"""
        try:
            return template.format(**kwargs)
        except KeyError as e:
            raise ValueError(f"缺少必需的参数: {e}")

    def validate_kwargs(self, required_keys: list, **kwargs) -> None:
        """验证必需参数"""
        missing_keys = [key for key in required_keys if key not in kwargs]
        if missing_keys:
            raise ValueError(f"缺少必需参数: {missing_keys}")


class PromptTemplate(BaseModel):
    """提示词模板"""

    template: str
    required_vars: list[str] = []
    optional_vars: list[str] = []

    def render(self, **kwargs) -> str:
        """渲染模板"""
        # 检查必需变量
        missing_vars = [var for var in self.required_vars if var not in kwargs]
        if missing_vars:
            raise ValueError(f"缺少必需变量: {missing_vars}")

        # 渲染模板
        try:
            return self.template.format(**kwargs)
        except KeyError as e:
            raise ValueError(f"模板变量错误: {e}")

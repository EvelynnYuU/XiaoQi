"""简化版Agent工作流的工具基类"""

from abc import ABC, abstractmethod
from typing import Any, Dict, Optional
from pydantic import BaseModel

from schema.models import ToolResult


class BaseTool(ABC, BaseModel):
    """所有工具的基类"""

    name: str
    description: str
    parameters: Optional[Dict[str, Any]] = None

    class Config:
        arbitrary_types_allowed = True

    @abstractmethod
    async def execute(self, **kwargs) -> ToolResult:
        """执行工具"""
        pass

    def to_param(self) -> Dict[str, Any]:
        """转换为函数调用格式"""
        return {
            "type": "function",
            "function": {
                "name": self.name,
                "description": self.description,
                "parameters": self.parameters or {}
            }
        }

    def success_response(self, data: Any) -> ToolResult:
        """创建成功响应"""
        return ToolResult(output=data, success=True)

    def fail_response(self, error_msg: str) -> ToolResult:
        """创建失败响应"""
        return ToolResult(error=error_msg, success=False)

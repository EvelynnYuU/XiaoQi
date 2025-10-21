"""简化版Agent工作流的核心数据模型"""

from enum import Enum
from typing import List, Optional, Any, Dict
from pydantic import BaseModel, Field


class Role(str, Enum):
    """消息角色枚举"""
    SYSTEM = "system"
    USER = "user"
    ASSISTANT = "assistant"
    TOOL = "tool"


class AgentState(str, Enum):
    """Agent执行状态"""
    IDLE = "IDLE"
    RUNNING = "RUNNING"
    FINISHED = "FINISHED"
    ERROR = "ERROR"


class Message(BaseModel):
    """对话消息模型"""
    role: str = Field(..., description="消息角色")
    content: Optional[str] = Field(None, description="消息内容")
    tool_calls: Optional[List[Dict[str, Any]]] = Field(None, description="工具调用")
    tool_call_id: Optional[str] = Field(None, description="工具调用ID")
    name: Optional[str] = Field(None, description="工具名称")

    def to_dict(self) -> Dict[str, Any]:
        """转换为字典格式"""
        result = {"role": self.role}
        if self.content is not None:
            result["content"] = self.content
        if self.tool_calls is not None:
            result["tool_calls"] = self.tool_calls
        if self.tool_call_id is not None:
            result["tool_call_id"] = self.tool_call_id
        if self.name is not None:
            result["name"] = self.name
        return result


class Memory(BaseModel):
    """Agent内存管理"""
    messages: List[Message] = Field(default_factory=list, description="消息列表")
    max_messages: int = Field(default=50, description="最大消息数量")

    def add_message(self, message: Message) -> None:
        """添加消息到内存"""
        self.messages.append(message)
        # 保持消息数量在限制内
        if len(self.messages) > self.max_messages:
            self.messages = self.messages[-self.max_messages:]

    def get_recent_messages(self, n: int = 10) -> List[Message]:
        """获取最近的n条消息"""
        return self.messages[-n:] if n > 0 else self.messages

    def clear(self) -> None:
        """清空内存"""
        self.messages.clear()

    def to_dict_list(self) -> List[Dict[str, Any]]:
        """转换为字典列表"""
        return [msg.to_dict() for msg in self.messages]


class ToolResult(BaseModel):
    """工具执行结果"""
    output: Any = Field(default=None, description="工具输出")
    error: Optional[str] = Field(default=None, description="错误信息")
    success: bool = Field(default=True, description="是否成功")

    def __str__(self) -> str:
        if self.error:
            return f"Error: {self.error}"
        return str(self.output) if self.output is not None else "No output"

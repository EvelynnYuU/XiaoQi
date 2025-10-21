"""简化版Agent工作流的提示词模块"""

from .base import BasePrompt
from .agent_prompts import AgentPrompts
from .system_prompts import SystemPrompts

__all__ = ["BasePrompt", "AgentPrompts", "SystemPrompts"]

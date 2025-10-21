"""终止工具"""

from .base import BaseTool, ToolResult


class TerminateTool(BaseTool):
    """终止Agent执行的工具"""

    def __init__(self):
        super().__init__(
            name="terminate",
            description="终止Agent的执行，表示任务完成",
            parameters={
                "type": "object",
                "properties": {
                    "reason": {
                        "type": "string",
                        "description": "终止的原因或总结"
                    }
                },
                "required": ["reason"]
            }
        )

    async def execute(self, reason: str) -> ToolResult:
        """执行终止操作"""
        return self.success_response(f"任务终止: {reason}")

"""Windows点击工具"""

import pyautogui
from typing import List, Literal
from .base import BaseTool, ToolResult


class WindowsClickTool(BaseTool):
    """Windows点击工具"""

    name = "windows_click"
    description = "在Windows桌面上点击指定坐标位置"
    parameters = {
        "type": "object",
        "properties": {
            "x": {
                "type": "integer",
                "description": "X坐标"
            },
            "y": {
                "type": "integer",
                "description": "Y坐标"
            },
            "button": {
                "type": "string",
                "enum": ["left", "right", "middle"],
                "description": "鼠标按钮类型",
                "default": "left"
            },
            "clicks": {
                "type": "integer",
                "description": "点击次数",
                "default": 1
            }
        },
        "required": ["x", "y"]
    }

    async def execute(self, x: int, y: int, button: str = "left", clicks: int = 1) -> ToolResult:
        """执行点击操作"""
        try:
            pyautogui.click(x=x, y=y, button=button, clicks=clicks)
            return self.success_response(f"在坐标 ({x}, {y}) 执行了 {clicks} 次 {button} 点击")
        except Exception as e:
            return self.fail_response(f"点击操作失败: {str(e)}")

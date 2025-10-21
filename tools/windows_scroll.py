"""Windows滚动工具"""

import pyautogui
from typing import List, Literal
from .base import BaseTool, ToolResult


class WindowsScrollTool(BaseTool):
    """Windows滚动工具"""

    name = "windows_scroll"
    description = "在Windows桌面上执行滚动操作"
    parameters = {
        "type": "object",
        "properties": {
            "x": {
                "type": "integer",
                "description": "X坐标（可选，不提供则使用当前鼠标位置）"
            },
            "y": {
                "type": "integer",
                "description": "Y坐标（可选，不提供则使用当前鼠标位置）"
            },
            "direction": {
                "type": "string",
                "enum": ["up", "down", "left", "right"],
                "description": "滚动方向"
            },
            "clicks": {
                "type": "integer",
                "description": "滚动次数",
                "default": 1
            }
        },
        "required": ["direction"]
    }

    async def execute(self, direction: str, x: int = None, y: int = None, clicks: int = 1) -> ToolResult:
        """执行滚动操作"""
        try:
            # 如果提供了坐标，先移动鼠标到该位置
            if x is not None and y is not None:
                pyautogui.moveTo(x, y)

            # 执行滚动操作
            if direction == "up":
                pyautogui.scroll(clicks)
            elif direction == "down":
                pyautogui.scroll(-clicks)
            elif direction == "left":
                pyautogui.hscroll(-clicks)
            elif direction == "right":
                pyautogui.hscroll(clicks)
            else:
                return self.fail_response(f"不支持的滚动方向: {direction}")

            location = f"({x}, {y})" if x is not None and y is not None else "当前鼠标位置"
            return self.success_response(f"在 {location} 向 {direction} 滚动了 {clicks} 次")

        except Exception as e:
            return self.fail_response(f"滚动操作失败: {str(e)}")

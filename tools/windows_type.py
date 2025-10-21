"""Windows输入工具"""

import pyautogui
from typing import List
from .base import BaseTool, ToolResult


class WindowsTypeTool(BaseTool):
    """Windows文本输入工具"""

    name = "windows_type"
    description = "在Windows桌面上输入文本"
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
            "text": {
                "type": "string",
                "description": "要输入的文本"
            },
            "clear": {
                "type": "boolean",
                "description": "是否清除现有文本",
                "default": False
            },
            "press_enter": {
                "type": "boolean",
                "description": "输入后是否按回车",
                "default": False
            }
        },
        "required": ["x", "y", "text"]
    }

    async def execute(self, x: int, y: int, text: str, clear: bool = False, press_enter: bool = False) -> ToolResult:
        """执行文本输入操作"""
        try:
            # 先点击目标位置
            pyautogui.click(x=x, y=y)

            # 如果需要清除现有文本
            if clear:
                pyautogui.hotkey('ctrl', 'a')
                pyautogui.press('backspace')

            # 输入文本
            pyautogui.typewrite(text, interval=0.1)

            # 如果需要按回车
            if press_enter:
                pyautogui.press('enter')

            return self.success_response(f"在坐标 ({x}, {y}) 输入了文本: '{text}'")
        except Exception as e:
            return self.fail_response(f"文本输入失败: {str(e)}")

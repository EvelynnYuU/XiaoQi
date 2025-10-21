"""Windows键盘工具"""

import pyautogui
from typing import List, Literal
from .base import BaseTool, ToolResult


class WindowsKeyboardTool(BaseTool):
    """Windows键盘操作工具"""

    name = "windows_keyboard"
    description = "执行Windows键盘操作，包括按键和快捷键"
    parameters = {
        "type": "object",
        "properties": {
            "action": {
                "type": "string",
                "enum": ["key", "shortcut"],
                "description": "操作类型：单个按键或快捷键"
            },
            "key": {
                "type": "string",
                "description": "单个按键名称（如'enter', 'escape', 'tab'等）"
            },
            "shortcut": {
                "type": "array",
                "items": {"type": "string"},
                "description": "快捷键组合（如['ctrl', 'c']）"
            }
        },
        "required": ["action"]
    }

    async def execute(self, action: str, key: str = None, shortcut: List[str] = None) -> ToolResult:
        """执行键盘操作"""
        try:
            if action == "key":
                if not key:
                    return self.fail_response("按键操作需要提供key参数")
                pyautogui.press(key)
                return self.success_response(f"按下了按键: {key}")

            elif action == "shortcut":
                if not shortcut:
                    return self.fail_response("快捷键操作需要提供shortcut参数")
                pyautogui.hotkey(*shortcut)
                return self.success_response(f"按下了快捷键: {'+'.join(shortcut)}")

            else:
                return self.fail_response(f"不支持的操作类型: {action}")

        except Exception as e:
            return self.fail_response(f"键盘操作失败: {str(e)}")

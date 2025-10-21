"""Windows剪贴板工具"""

import pyperclip
from typing import Literal
from .base import BaseTool, ToolResult


class WindowsClipboardTool(BaseTool):
    """Windows剪贴板工具"""

    def __init__(self):
        super().__init__(
            name="windows_clipboard",
            description="操作Windows系统剪贴板，复制或粘贴文本",
            parameters={
                "type": "object",
                "properties": {
                    "mode": {
                        "type": "string",
                        "enum": ["copy", "paste"],
                        "description": "操作模式：复制或粘贴"
                    },
                    "text": {
                        "type": "string",
                        "description": "要复制的文本（仅在copy模式下使用）"
                    }
                },
                "required": ["mode"]
            }
        )

    async def execute(self, mode: str, text: str = None) -> ToolResult:
        """执行剪贴板操作"""
        try:
            if mode == "copy":
                if not text:
                    return self.fail_response("复制操作需要提供text参数")
                pyperclip.copy(text)
                return self.success_response(f"已复制到剪贴板: '{text}'")

            elif mode == "paste":
                clipboard_content = pyperclip.paste()
                return self.success_response(f"剪贴板内容: '{clipboard_content}'")

            else:
                return self.fail_response(f"不支持的操作模式: {mode}")

        except Exception as e:
            return self.fail_response(f"剪贴板操作失败: {str(e)}")

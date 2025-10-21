"""Windows截图工具"""

import pyautogui
import base64
from io import BytesIO
from .base import BaseTool, ToolResult


class WindowsScreenshotTool(BaseTool):
    """Windows截图工具"""

    name = "windows_screenshot"
    description = "捕获Windows桌面截图"
    parameters = {
        "type": "object",
        "properties": {
            "region": {
                "type": "object",
                "properties": {
                    "x": {"type": "integer", "description": "起始X坐标"},
                    "y": {"type": "integer", "description": "起始Y坐标"},
                    "width": {"type": "integer", "description": "宽度"},
                    "height": {"type": "integer", "description": "高度"}
                },
                "description": "截图区域（可选，不提供则截取全屏）"
            },
            "save_path": {
                "type": "string",
                "description": "保存路径（可选）"
            }
        }
    }

    async def execute(self, region: dict = None, save_path: str = None) -> ToolResult:
        """执行截图操作"""
        try:
            # 执行截图
            if region:
                screenshot = pyautogui.screenshot(region=(
                    region.get('x', 0),
                    region.get('y', 0),
                    region.get('width', 800),
                    region.get('height', 600)
                ))
            else:
                screenshot = pyautogui.screenshot()

            # 如果提供了保存路径，保存到文件
            if save_path:
                screenshot.save(save_path)
                return self.success_response(f"截图已保存到: {save_path}")

            # 否则返回base64编码的图片数据
            buffer = BytesIO()
            screenshot.save(buffer, format='PNG')
            img_data = buffer.getvalue()
            img_base64 = base64.b64encode(img_data).decode('utf-8')

            return self.success_response(f"截图完成，图片大小: {screenshot.size}")

        except Exception as e:
            return self.fail_response(f"截图操作失败: {str(e)}")

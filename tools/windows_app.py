"""Windows应用程序工具"""

import subprocess
import time
from typing import List
from .base import BaseTool, ToolResult


class WindowsAppTool(BaseTool):
    """Windows应用程序管理工具"""

    name = "windows_app"
    description = "管理Windows应用程序，包括启动、切换和获取应用信息"
    parameters = {
        "type": "object",
        "properties": {
            "action": {
                "type": "string",
                "enum": ["launch", "switch", "list"],
                "description": "操作类型：启动、切换或列出应用"
            },
            "app_name": {
                "type": "string",
                "description": "应用程序名称"
            }
        },
        "required": ["action"]
    }

    async def execute(self, action: str, app_name: str = None) -> ToolResult:
        """执行应用程序操作"""
        try:
            if action == "launch":
                if not app_name:
                    return self.fail_response("启动应用需要提供app_name参数")

                # 尝试启动应用程序
                try:
                    subprocess.Popen([app_name], shell=True)
                    time.sleep(1)  # 等待应用启动
                    return self.success_response(f"已启动应用程序: {app_name}")
                except Exception as e:
                    return self.fail_response(f"启动应用程序失败: {str(e)}")

            elif action == "switch":
                if not app_name:
                    return self.fail_response("切换应用需要提供app_name参数")

                # 使用Alt+Tab切换应用（简化实现）
                import pyautogui
                pyautogui.hotkey('alt', 'tab')
                return self.success_response(f"尝试切换到应用程序: {app_name}")

            elif action == "list":
                # 获取运行中的进程列表
                try:
                    result = subprocess.run(['tasklist', '/fo', 'csv'],
                                          capture_output=True, text=True, shell=True)
                    if result.returncode == 0:
                        lines = result.stdout.strip().split('\n')[1:]  # 跳过标题行
                        apps = []
                        for line in lines:
                            if line.strip():
                                parts = line.split(',')
                                if len(parts) > 0:
                                    app_name = parts[0].strip('"')
                                    apps.append(app_name)

                        return self.success_response(f"运行中的应用程序:\n" + "\n".join(apps[:20]))  # 只显示前20个
                    else:
                        return self.fail_response("获取应用程序列表失败")
                except Exception as e:
                    return self.fail_response(f"获取应用程序列表失败: {str(e)}")

            else:
                return self.fail_response(f"不支持的操作类型: {action}")

        except Exception as e:
            return self.fail_response(f"应用程序操作失败: {str(e)}")

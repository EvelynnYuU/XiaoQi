"""文件操作工具"""

import os
from pathlib import Path
from typing import Dict, Any
from .base import BaseTool, ToolResult


class FileOpsTool(BaseTool):
    """文件操作工具"""

    def __init__(self):
        super().__init__(
            name="file_ops",
            description="执行基本的文件操作，如读取、写入、列出文件等",
            parameters={
        "type": "object",
        "properties": {
            "operation": {
                "type": "string",
                "enum": ["read", "write", "list", "exists"],
                "description": "要执行的操作类型"
            },
            "path": {
                "type": "string",
                "description": "文件或目录路径"
            },
            "content": {
                "type": "string",
                "description": "要写入的内容（仅用于write操作）"
            }
        },
        "required": ["operation", "path"]
            }
        )

    async def execute(self, operation: str, path: str, content: str = None) -> ToolResult:
        """执行文件操作"""
        try:
            file_path = Path(path)

            if operation == "read":
                if not file_path.exists():
                    return self.fail_response(f"文件不存在: {path}")
                if not file_path.is_file():
                    return self.fail_response(f"路径不是文件: {path}")

                with open(file_path, 'r', encoding='utf-8') as f:
                    file_content = f.read()
                return self.success_response(f"文件内容:\n{file_content}")

            elif operation == "write":
                if content is None:
                    return self.fail_response("写入操作需要提供content参数")

                # 确保目录存在
                file_path.parent.mkdir(parents=True, exist_ok=True)

                with open(file_path, 'w', encoding='utf-8') as f:
                    f.write(content)
                return self.success_response(f"成功写入文件: {path}")

            elif operation == "list":
                if not file_path.exists():
                    return self.fail_response(f"路径不存在: {path}")

                if file_path.is_file():
                    return self.success_response(f"这是一个文件: {path}")

                files = []
                for item in file_path.iterdir():
                    files.append(f"{'[DIR]' if item.is_dir() else '[FILE]'} {item.name}")

                return self.success_response(f"目录内容:\n" + "\n".join(files))

            elif operation == "exists":
                exists = file_path.exists()
                return self.success_response(f"路径 {'存在' if exists else '不存在'}: {path}")

            else:
                return self.fail_response(f"不支持的操作: {operation}")

        except PermissionError:
            return self.fail_response(f"权限不足: {path}")
        except Exception as e:
            return self.fail_response(f"文件操作错误: {str(e)}")

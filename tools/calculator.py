"""计算器工具"""

import ast
import operator
from typing import Dict, Any
from .base import BaseTool, ToolResult


class CalculatorTool(BaseTool):
    """简单的数学计算器工具"""

    def __init__(self):
        super().__init__(
            name="calculator",
            description="执行基本的数学计算，支持加减乘除和括号",
            parameters={
                "type": "object",
                "properties": {
                    "expression": {
                        "type": "string",
                        "description": "要计算的数学表达式，如 '2 + 3 * 4'"
                    }
                },
                "required": ["expression"]
            }
        )

    async def execute(self, expression: str) -> ToolResult:
        """执行数学计算"""
        try:
            # 使用ast.literal_eval进行安全的表达式求值
            # 但首先需要处理一些基本的数学运算
            if not expression.strip():
                return self.fail_response("表达式不能为空")

            # 简单的安全检查，只允许数字、运算符和括号
            allowed_chars = set('0123456789+-*/()., ')
            if not all(c in allowed_chars for c in expression):
                return self.fail_response("表达式包含不安全的字符")

            # 使用eval进行计算（在实际应用中应该使用更安全的解析器）
            result = eval(expression)

            return self.success_response(f"{expression} = {result}")

        except ZeroDivisionError:
            return self.fail_response("除零错误")
        except SyntaxError:
            return self.fail_response("表达式语法错误")
        except Exception as e:
            return self.fail_response(f"计算错误: {str(e)}")

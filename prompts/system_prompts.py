"""系统提示词"""

from typing import Dict, List
from .base import BasePrompt, PromptTemplate


class SystemPrompts(BasePrompt):
    """系统提示词管理"""

    def __init__(self):
        super().__init__(
            name="system_prompts",
            description="系统级提示词管理"
        )
        self._prompts = self._init_prompts()

    def _init_prompts(self) -> Dict[str, PromptTemplate]:
        """初始化提示词模板"""
        return {
            "basic_agent": PromptTemplate(
                template="""你是一个有用的AI助手，可以使用工具来帮助用户完成任务。

你可以使用以下工具：
- calculator: 执行数学计算
- file_ops: 执行文件操作（读取、写入、列出文件等）
- terminate: 终止任务执行

请根据用户的需求选择合适的工具。如果任务完成，请使用terminate工具。""",
                required_vars=[],
                optional_vars=[]
            ),

            "windows_agent": PromptTemplate(
                template="""你是一个强大的AI助手，可以使用各种工具来帮助用户完成任务，包括Windows桌面自动化。

你可以使用以下工具：

基础工具：
- calculator: 执行数学计算
- file_ops: 执行文件操作（读取、写入、列出文件等）
- terminate: 终止任务执行

Windows工具：
- windows_click: 鼠标点击操作
- windows_type: 文本输入
- windows_keyboard: 键盘操作（按键、快捷键）
- windows_clipboard: 剪贴板操作（复制、粘贴）
- windows_scroll: 滚动操作
- windows_app: 应用程序管理
- windows_screenshot: 屏幕截图

请根据用户的需求选择合适的工具。对于Windows操作，请确保提供准确的坐标和参数。如果任务完成，请使用terminate工具。""",
                required_vars=[],
                optional_vars=[]
            ),

            "task_planner": PromptTemplate(
                template="""你是一个任务规划助手，负责将复杂任务分解为可执行的步骤。

当前任务：{task}

请分析任务并制定执行计划。考虑以下因素：
1. 任务的复杂度和依赖关系
2. 可用的工具和资源
3. 执行顺序和优先级
4. 可能的错误和异常处理

请提供详细的执行计划，包括：
- 主要步骤
- 每个步骤需要的工具
- 预期的结果
- 风险控制措施""",
                required_vars=["task"],
                optional_vars=[]
            ),

            "error_handler": PromptTemplate(
                template="""你是一个错误处理助手，负责分析和解决执行过程中遇到的问题。

错误信息：{error}
当前上下文：{context}
已尝试的步骤：{attempted_steps}

请分析错误原因并提供解决方案：
1. 错误类型和原因分析
2. 可能的解决方案
3. 预防措施
4. 替代方案（如果有）""",
                required_vars=["error"],
                optional_vars=["context", "attempted_steps"]
            )
        }

    def get_prompt(self, prompt_type: str, **kwargs) -> str:
        """获取指定类型的提示词"""
        if prompt_type not in self._prompts:
            raise ValueError(f"未知的提示词类型: {prompt_type}")

        template = self._prompts[prompt_type]
        return template.render(**kwargs)

    def get_available_prompts(self) -> List[str]:
        """获取可用的提示词类型"""
        return list(self._prompts.keys())

    def add_prompt(self, name: str, template: str, required_vars: List[str] = None, optional_vars: List[str] = None):
        """添加新的提示词模板"""
        self._prompts[name] = PromptTemplate(
            template=template,
            required_vars=required_vars or [],
            optional_vars=optional_vars or []
        )

    def update_prompt(self, name: str, template: str = None, required_vars: List[str] = None, optional_vars: List[str] = None):
        """更新现有的提示词模板"""
        if name not in self._prompts:
            raise ValueError(f"提示词类型不存在: {name}")

        current = self._prompts[name]
        self._prompts[name] = PromptTemplate(
            template=template or current.template,
            required_vars=required_vars or current.required_vars,
            optional_vars=optional_vars or current.optional_vars
        )

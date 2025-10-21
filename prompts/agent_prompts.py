"""Agent提示词"""

from typing import Dict, List
from .base import BasePrompt, PromptTemplate


class AgentPrompts(BasePrompt):
    """Agent提示词管理"""

    def __init__(self):
        super().__init__(
            name="agent_prompts",
            description="Agent专用提示词管理"
        )
        self._prompts = self._init_prompts()

    def _init_prompts(self) -> Dict[str, PromptTemplate]:
        """初始化Agent提示词模板"""
        return {
            "thinking": PromptTemplate(
                template="""请分析当前情况并决定下一步行动。

当前状态：
- 用户请求：{user_request}
- 可用工具：{available_tools}
- 历史记录：{history}

请考虑：
1. 用户的具体需求
2. 最适合的工具选择
3. 执行顺序和参数
4. 可能的错误处理

请提供你的思考过程和决策。""",
                required_vars=["user_request", "available_tools"],
                optional_vars=["history"]
            ),

            "tool_selection": PromptTemplate(
                template="""请根据当前任务选择合适的工具。

任务描述：{task}
可用工具：{tools}
工具描述：{tool_descriptions}

请分析：
1. 任务的核心需求
2. 每个工具的适用性
3. 工具组合的可能性
4. 执行顺序

推荐工具：{recommended_tools}""",
                required_vars=["task", "tools"],
                optional_vars=["tool_descriptions", "recommended_tools"]
            ),

            "execution_plan": PromptTemplate(
                template="""请制定详细的执行计划。

目标：{goal}
可用资源：{resources}
约束条件：{constraints}

执行计划：
1. 分析阶段：{analysis_steps}
2. 准备阶段：{preparation_steps}
3. 执行阶段：{execution_steps}
4. 验证阶段：{verification_steps}

风险控制：
- 潜在问题：{potential_issues}
- 预防措施：{preventive_measures}
- 应急方案：{contingency_plans}""",
                required_vars=["goal"],
                optional_vars=["resources", "constraints", "analysis_steps", "preparation_steps", "execution_steps", "verification_steps", "potential_issues", "preventive_measures", "contingency_plans"]
            ),

            "error_recovery": PromptTemplate(
                template="""请处理执行过程中的错误。

错误类型：{error_type}
错误信息：{error_message}
当前状态：{current_state}
已执行步骤：{executed_steps}

恢复策略：
1. 错误分析：{error_analysis}
2. 影响评估：{impact_assessment}
3. 恢复步骤：{recovery_steps}
4. 预防措施：{prevention_measures}

请提供具体的恢复方案。""",
                required_vars=["error_type", "error_message"],
                optional_vars=["current_state", "executed_steps", "error_analysis", "impact_assessment", "recovery_steps", "prevention_measures"]
            ),

            "completion_summary": PromptTemplate(
                template="""请总结任务执行结果。

任务：{original_task}
执行步骤：{executed_steps}
最终结果：{final_result}
遇到的问题：{issues_encountered}
解决方案：{solutions_applied}

总结：
- 任务完成度：{completion_rate}
- 主要成就：{achievements}
- 经验教训：{lessons_learned}
- 改进建议：{improvement_suggestions}""",
                required_vars=["original_task", "executed_steps", "final_result"],
                optional_vars=["issues_encountered", "solutions_applied", "completion_rate", "achievements", "lessons_learned", "improvement_suggestions"]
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

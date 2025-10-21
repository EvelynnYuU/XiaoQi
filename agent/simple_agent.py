"""简化版Agent实现"""

import json
from typing import List, Dict, Any
from agent.base import BaseAgent
from tools.base import BaseTool
from schema.models import Message, AgentState
from prompts import SystemPrompts, AgentPrompts


class SimpleAgent(BaseAgent):
    """简化版Agent实现"""

    def __init__(self, llm_client, tools: List[BaseTool], name: str = "SimpleAgent", prompt_type: str = "basic_agent"):
        """
        初始化简化版Agent

        Args:
            llm_client: LLM客户端
            tools: 可用工具列表
            name: Agent名称
            prompt_type: 提示词类型
        """
        super().__init__(llm_client, name)
        self.tools = {tool.name: tool for tool in tools}

        # 初始化提示词管理器
        self.system_prompts = SystemPrompts()
        self.agent_prompts = AgentPrompts()

        # 设置系统提示词
        self.prompt_type = prompt_type
        self.system_prompt = self._get_system_prompt()

    def _get_system_prompt(self) -> str:
        """获取系统提示词"""
        try:
            # 获取工具列表
            tool_names = list(self.tools.keys())
            tool_descriptions = [f"- {name}: {tool.description}" for name, tool in self.tools.items()]

            # 根据提示词类型获取系统提示词
            if self.prompt_type == "windows_agent":
                return self.system_prompts.get_prompt("windows_agent")
            elif self.prompt_type == "task_planner":
                return self.system_prompts.get_prompt("task_planner", task="用户任务")
            else:
                return self.system_prompts.get_prompt("basic_agent")
        except Exception as e:
            # 回退到默认提示词
            return """你是一个有用的AI助手，可以使用工具来帮助用户完成任务。
请根据用户的需求选择合适的工具。如果任务完成，请使用terminate工具。"""

    def update_system_prompt(self, prompt_type: str = None, custom_prompt: str = None) -> None:
        """更新系统提示词"""
        if custom_prompt:
            self.system_prompt = custom_prompt
        elif prompt_type:
            self.prompt_type = prompt_type
            self.system_prompt = self._get_system_prompt()

    def get_thinking_prompt(self, user_request: str, history: str = "") -> str:
        """获取思考提示词"""
        try:
            available_tools = list(self.tools.keys())
            return self.agent_prompts.get_prompt(
                "thinking",
                user_request=user_request,
                available_tools=available_tools,
                history=history
            )
        except Exception:
            return f"请分析用户请求: {user_request}"

    async def think(self) -> bool:
        """思考下一步行动"""
        try:
            # 构建消息历史
            messages = [msg.to_dict() for msg in self.memory.messages]

            # 获取工具定义
            tools = [tool.to_param() for tool in self.tools.values()]

            # 获取LLM响应
            response = await self.llm_client.chat_with_tools(
                messages=messages,
                tools=tools,
                tool_choice="auto"
            )

            # 处理响应
            if response.get("tool_calls"):
                # 有工具调用
                self.memory.add_message(Message(
                    role="assistant",
                    content=response.get("content", ""),
                    tool_calls=response["tool_calls"]
                ))
                return True
            else:
                # 没有工具调用，直接回复
                self.memory.add_message(Message(
                    role="assistant",
                    content=response.get("content", "")
                ))
                return False

        except Exception as e:
            print(f"思考过程出错: {e}")
            self.memory.add_message(Message(
                role="assistant",
                content=f"抱歉，处理请求时出现错误: {str(e)}"
            ))
            return False

    async def act(self) -> str:
        """执行行动"""
        last_message = self.memory.messages[-1]

        if not last_message.tool_calls:
            return last_message.content or "No content"

        results = []
        for tool_call in last_message.tool_calls:
            tool_name = tool_call["function"]["name"]
            tool_args = json.loads(tool_call["function"]["arguments"])

            if tool_name in self.tools:
                try:
                    # 执行工具
                    result = await self.tools[tool_name].execute(**tool_args)

                    # 添加工具结果到内存
                    self.memory.add_message(Message(
                        role="tool",
                        content=str(result),
                        tool_call_id=tool_call["id"],
                        name=tool_name
                    ))

                    results.append(f"工具 {tool_name}: {result}")

                    # 检查是否是终止工具
                    if tool_name == "terminate":
                        self.state = AgentState.FINISHED
                        results.append("任务已终止")
                    else:
                        # 检查是否应该自动终止（简单任务完成）
                        if tool_name == "calculator" and "=" in str(result):
                            # 计算任务完成，可以终止
                            self.state = AgentState.FINISHED
                            results.append("计算任务完成，自动终止")

                except Exception as e:
                    error_msg = f"工具 {tool_name} 执行失败: {str(e)}"
                    results.append(error_msg)

                    # 添加错误消息到内存
                    self.memory.add_message(Message(
                        role="tool",
                        content=error_msg,
                        tool_call_id=tool_call["id"],
                        name=tool_name
                    ))
            else:
                error_msg = f"未知工具: {tool_name}"
                results.append(error_msg)

                # 添加错误消息到内存
                self.memory.add_message(Message(
                    role="tool",
                    content=error_msg,
                    tool_call_id=tool_call["id"],
                    name=tool_name
                ))

        return "\n".join(results)

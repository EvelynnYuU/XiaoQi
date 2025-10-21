"""简化版Agent基类"""

from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional
from schema.models import Message, Memory, AgentState
from llm.client import SimpleLLMClient


class BaseAgent(ABC):
    """Agent基类"""

    def __init__(self, llm_client: SimpleLLMClient, name: str = "Agent"):
        """
        初始化Agent

        Args:
            llm_client: LLM客户端
            name: Agent名称
        """
        self.llm_client = llm_client
        self.name = name
        self.memory = Memory()
        self.state = AgentState.IDLE
        self.max_steps = 10
        self.current_step = 0

    @abstractmethod
    async def think(self) -> bool:
        """
        思考下一步行动

        Returns:
            bool: 是否需要执行行动
        """
        pass

    @abstractmethod
    async def act(self) -> str:
        """
        执行行动

        Returns:
            str: 行动结果
        """
        pass

    async def step(self) -> str:
        """
        执行一个完整的思考-行动步骤

        Returns:
            str: 步骤结果
        """
        if self.state != AgentState.RUNNING:
            self.state = AgentState.RUNNING

        should_act = await self.think()
        if not should_act:
            return "No action needed"

        result = await self.act()
        self.current_step += 1

        # 检查是否达到最大步数
        if self.current_step >= self.max_steps:
            self.state = AgentState.FINISHED

        return result

    async def run(self, initial_message: str = None) -> str:
        """
        运行Agent主循环

        Args:
            initial_message: 初始消息

        Returns:
            str: 执行结果
        """
        if initial_message:
            self.memory.add_message(Message(
                role="user",
                content=initial_message
            ))

        self.state = AgentState.RUNNING
        self.current_step = 0
        results = []

        while (self.state == AgentState.RUNNING and
               self.current_step < self.max_steps):

            try:
                step_result = await self.step()
                results.append(f"Step {self.current_step}: {step_result}")

                # 如果Agent决定终止，跳出循环
                if self.state == AgentState.FINISHED:
                    break

            except Exception as e:
                results.append(f"Step {self.current_step}: Error - {str(e)}")
                self.state = AgentState.ERROR
                break

        if self.state == AgentState.FINISHED:
            results.append("Task completed successfully")
        elif self.state == AgentState.ERROR:
            results.append("Task failed due to error")
        else:
            results.append(f"Task terminated after {self.max_steps} steps")

        return "\n".join(results)

    def reset(self):
        """重置Agent状态"""
        self.memory.clear()
        self.state = AgentState.IDLE
        self.current_step = 0

"""简化版Agent工作流主入口文件"""

import asyncio
import os
from typing import List

from llm.client import SimpleLLMClient
from agent.simple_agent import SimpleAgent
from tools.calculator import CalculatorTool
from tools.file_ops import FileOpsTool
from tools.terminate import TerminateTool
# Windows工具
# Windows工具暂时禁用，需要修复Pydantic字段问题
# from tools.windows_click import WindowsClickTool
# from tools.windows_type import WindowsTypeTool
# from tools.windows_keyboard import WindowsKeyboardTool
# from tools.windows_clipboard import WindowsClipboardTool
# from tools.windows_scroll import WindowsScrollTool
# from tools.windows_app import WindowsAppTool
# from tools.windows_screenshot import WindowsScreenshotTool
from configs import AppConfig
from schema.models import Message


async def main():
    """主函数"""
    print("🤖 简化版Agent工作流启动")
    print("=" * 50)

    try:
        # 从环境变量加载配置
        config = AppConfig()
        print(f"✅ 配置加载成功")
        print(f"   - 模型: {config.llm_config.model}")
        print(f"   - Agent: {config.agent_config.agent_name}")
        print(f"   - 最大步数: {config.agent_config.max_steps}")

        # 初始化LLM客户端
        llm_client = SimpleLLMClient(
            api_key=config.llm_config.api_key,
            model=config.llm_config.model,
            base_url=config.llm_config.base_url
        )
        print("✅ LLM客户端初始化成功")

        # 初始化工具
        tools = [
            CalculatorTool(),
            FileOpsTool(),
            TerminateTool(),
            # Windows工具暂时禁用
            # WindowsClickTool(),
            # WindowsTypeTool(),
            # WindowsKeyboardTool(),
            # WindowsClipboardTool(),
            # WindowsScrollTool(),
            # WindowsAppTool(),
            # WindowsScreenshotTool()
        ]
        print(f"✅ 工具初始化成功: {[tool.name for tool in tools]}")

        # 创建Agent
        agent = SimpleAgent(
            llm_client=llm_client,
            tools=tools,
            name=config.agent_config.agent_name,
            prompt_type=config.agent_config.system_prompt_type
        )
        agent.max_steps = config.agent_config.max_steps
        print("✅ Agent创建成功")

        # 交互循环
        print("\n💬 开始对话 (输入 'quit' 退出)")
        print("-" * 50)

        while True:
            try:
                user_input = input("\n👤 用户: ").strip()

                if user_input.lower() in ['quit', 'exit', '退出']:
                    print("👋 再见!")
                    break

                if not user_input:
                    continue

                print("\n🤖 Agent思考中...")

                # 运行Agent
                result = await agent.run(user_input)

                print(f"\n🤖 Agent: {result}")

                # 重置Agent状态（可选）
                # agent.reset()

            except KeyboardInterrupt:
                print("\n\n👋 用户中断，退出程序")
                break
            except Exception as e:
                print(f"\n❌ 错误: {str(e)}")
                continue

    except Exception as e:
        print(f"❌ 初始化失败: {str(e)}")
        print("请检查环境变量设置，特别是OPENAI_API_KEY")


async def demo():
    """演示函数"""
    print("🎯 运行演示...")

    try:
        # 从配置文件加载配置
        config = AppConfig()
        print(f"✅ 配置加载成功")
        print(f"   - 模型: {config.llm_config.model}")
        print(f"   - API密钥: {'已设置' if config.llm_config.api_key else '未设置'}")

        # 初始化LLM客户端
        llm_client = SimpleLLMClient(
            api_key=config.llm_config.api_key,
            model=config.llm_config.model,
            base_url=config.llm_config.base_url
        )
        print("✅ LLM客户端初始化成功")
    except Exception as e:
        print(f"❌ 配置加载失败: {e}")
        return
    # 初始化工具
    tools = [
        CalculatorTool(),
        FileOpsTool(),
        TerminateTool(),
        # Windows工具暂时禁用
        # WindowsClickTool(),
        # WindowsTypeTool(),
        # WindowsKeyboardTool(),
        # WindowsClipboardTool(),
        # WindowsScrollTool(),
        # WindowsAppTool(),
        # WindowsScreenshotTool()
    ]
    print(f"✅ 工具初始化成功: {[tool.name for tool in tools]}")

    # 创建Agent
    agent = SimpleAgent(
        llm_client=llm_client,
        tools=tools,
        name=config.agent_config.agent_name,
        prompt_type=config.agent_config.system_prompt_type
    )
    agent.max_steps = config.agent_config.max_steps
    print("✅ Agent创建成功")

    # 演示任务
    demo_tasks = [
        "请计算 2 + 3 * 4 的结果",
        "创建一个名为test.txt的文件，内容为'Hello World'",
        "列出当前目录的文件",
        "任务完成，请终止"
    ]

    for task in demo_tasks:
        print(f"\n📝 任务: {task}")
        print("-" * 30)

        result = await agent.run(task)
        print(f"🤖 结果: {result}")
        print()


if __name__ == "__main__":
    import sys

    if len(sys.argv) > 1 and sys.argv[1] == "demo":
        asyncio.run(demo())
    else:
        asyncio.run(main())

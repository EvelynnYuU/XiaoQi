"""简化版Agent工作流使用示例"""

import asyncio
import os
from llm.client import SimpleLLMClient
from agent.simple_agent import SimpleAgent
from tools.calculator import CalculatorTool
from tools.file_ops import FileOpsTool
from tools.terminate import TerminateTool
# Windows工具暂时禁用
# from tools.windows_click import WindowsClickTool
# from tools.windows_type import WindowsTypeTool
# from tools.windows_keyboard import WindowsKeyboardTool
# from tools.windows_clipboard import WindowsClipboardTool
# from tools.windows_scroll import WindowsScrollTool
# from tools.windows_app import WindowsAppTool
# from tools.windows_screenshot import WindowsScreenshotTool


async def basic_example():
    """基础使用示例"""
    print("🎯 基础使用示例")
    print("=" * 40)

    # 初始化LLM客户端（需要设置OPENAI_API_KEY环境变量）
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        print("❌ 请设置OPENAI_API_KEY环境变量")
        return

    llm_client = SimpleLLMClient(api_key=api_key)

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

    # 创建Agent
    agent = SimpleAgent(llm_client=llm_client, tools=tools)

    # 执行任务
    task = "请计算 15 + 25 * 2 的结果"
    print(f"📝 任务: {task}")

    result = await agent.run(task)
    print(f"🤖 结果: {result}")


async def file_operations_example():
    """文件操作示例"""
    print("\n🎯 文件操作示例")
    print("=" * 40)

    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        print("❌ 请设置OPENAI_API_KEY环境变量")
        return

    llm_client = SimpleLLMClient(api_key=api_key)
    tools = [CalculatorTool(), FileOpsTool(), TerminateTool()]
    agent = SimpleAgent(llm_client=llm_client, tools=tools)

    # 文件操作任务
    tasks = [
        "创建一个名为demo.txt的文件，内容为'Hello from SimpleAgent!'",
        "读取demo.txt文件的内容",
        "列出当前目录的文件"
    ]

    for task in tasks:
        print(f"\n📝 任务: {task}")
        result = await agent.run(task)
        print(f"🤖 结果: {result}")

        # 重置Agent状态
        agent.reset()


async def multi_step_example():
    """多步骤任务示例"""
    print("\n🎯 多步骤任务示例")
    print("=" * 40)

    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        print("❌ 请设置OPENAI_API_KEY环境变量")
        return

    llm_client = SimpleLLMClient(api_key=api_key)
    tools = [CalculatorTool(), FileOpsTool(), TerminateTool()]
    agent = SimpleAgent(llm_client=llm_client, tools=tools)

    # 多步骤任务
    task = """
    请帮我完成以下任务：
    1. 计算 100 + 200 的结果
    2. 将结果写入到result.txt文件中
    3. 读取文件确认内容正确
    4. 任务完成后终止
    """

    print(f"📝 任务: {task}")
    result = await agent.run(task)
    print(f"🤖 结果: {result}")


async def tool_direct_example():
    """直接使用工具示例"""
    print("\n🎯 直接使用工具示例")
    print("=" * 40)

    # 直接使用计算器工具
    calculator = CalculatorTool()
    result = await calculator.execute(expression="2 + 3 * 4")
    print(f"计算器工具结果: {result}")

    # 直接使用文件操作工具
    file_ops = FileOpsTool()
    result = await file_ops.execute(
        operation="write",
        path="test_direct.txt",
        content="直接使用工具创建的文件"
    )
    print(f"文件操作工具结果: {result}")

    # 检查文件是否存在
    result = await file_ops.execute(
        operation="exists",
        path="test_direct.txt"
    )
    print(f"文件存在检查: {result}")


async def windows_tools_example():
    """Windows工具示例"""
    print("\n🎯 Windows工具示例")
    print("=" * 40)

    # 直接使用Windows工具
    print("1. 剪贴板工具测试:")
    clipboard = WindowsClipboardTool()
    result = await clipboard.execute(mode="copy", text="Hello from Windows tools!")
    print(f"剪贴板工具结果: {result}")

    result = await clipboard.execute(mode="paste")
    print(f"剪贴板内容: {result}")

    print("\n2. 键盘工具测试:")
    keyboard = WindowsKeyboardTool()
    result = await keyboard.execute(action="key", key="enter")
    print(f"键盘工具结果: {result}")

    print("\n3. 应用程序工具测试:")
    app_tool = WindowsAppTool()
    result = await app_tool.execute(action="list")
    print(f"应用程序列表: {result}")

    print("\n4. 截图工具测试:")
    screenshot = WindowsScreenshotTool()
    result = await screenshot.execute()
    print(f"截图工具结果: {result}")


async def windows_agent_example():
    """Windows Agent示例"""
    print("\n🎯 Windows Agent示例")
    print("=" * 40)

    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        print("❌ 请设置OPENAI_API_KEY环境变量")
        return

    llm_client = SimpleLLMClient(api_key=api_key)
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
    agent = SimpleAgent(llm_client=llm_client, tools=tools)

    # Windows相关任务
    windows_tasks = [
        "请复制文本'Hello Windows!'到剪贴板",
        "按一下回车键",
        "列出当前运行的应用程序",
        "任务完成，请终止"
    ]

    for task in windows_tasks:
        print(f"\n📝 任务: {task}")
        print("-" * 30)

        result = await agent.run(task)
        print(f"🤖 结果: {result}")

        # 重置Agent状态
        agent.reset()


async def main():
    """运行所有示例"""
    print("🚀 简化版Agent工作流示例")
    print("=" * 50)

    try:
        await basic_example()
        await file_operations_example()
        await multi_step_example()
        await tool_direct_example()
        await windows_tools_example()
        await windows_agent_example()

        print("\n✅ 所有示例运行完成!")

    except Exception as e:
        print(f"\n❌ 示例运行失败: {str(e)}")
        print("请确保已设置OPENAI_API_KEY环境变量")


if __name__ == "__main__":
    asyncio.run(main())

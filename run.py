#!/usr/bin/env python3
"""简化版Agent工作流快速启动脚本"""

import asyncio
import os
import sys
from pathlib import Path

# 添加当前目录到Python路径
current_dir = Path(__file__).parent
sys.path.insert(0, str(current_dir))

from main import main, demo


def check_requirements():
    """检查依赖是否安装"""
    try:
        import openai
        import pydantic
        return True
    except ImportError as e:
        print(f"❌ 缺少依赖: {e}")
        print("请运行: pip install -r requirements.txt")
        return False


def check_api_key():
    """检查API密钥"""
    try:
        from configs import AppConfig
        config = AppConfig()
        api_key = config.llm_config.api_key
        if not api_key:
            print("❌ 未设置API密钥")
            print("请在 config.toml 文件中设置 [llm] api_key 或设置环境变量 OPENAI_API_KEY")
            return False
        return True
    except Exception as e:
        print(f"❌ 配置加载失败: {e}")
        return False


def show_help():
    """显示帮助信息"""
    print("🤖 简化版Agent工作流")
    print("=" * 40)
    print("使用方法:")
    print("  python run.py          # 交互模式")
    print("  python run.py demo     # 演示模式")
    print("  python run.py example  # 运行示例")
    print("  python run.py test     # 测试基础功能")
    print("  python run.py help     # 显示帮助")
    print()
    print("环境变量:")
    print("  OPENAI_API_KEY         # OpenAI API密钥 (必需)")
    print("  OPENAI_MODEL           # 模型名称 (可选)")
    print("  AGENT_NAME             # Agent名称 (可选)")
    print("  AGENT_MAX_STEPS        # 最大步数 (可选)")


async def run_example():
    """运行示例"""
    try:
        from example import main as example_main
        await example_main()
    except ImportError:
        print("❌ 无法导入示例模块")
    except Exception as e:
        print(f"❌ 运行示例失败: {e}")


async def run_test():
    """运行基础功能测试"""
    try:
        print("🧪 运行基础功能测试")
        print("=" * 40)

        # 测试配置管理
        print("1. 测试配置管理...")
        from configs import AppConfig
        config = AppConfig()
        print(f"✅ 配置加载成功: {config.app_name}")

        # 测试提示词管理
        print("2. 测试提示词管理...")
        from prompts import SystemPrompts, AgentPrompts
        system_prompts = SystemPrompts()
        agent_prompts = AgentPrompts()
        print(f"✅ 系统提示词: {len(system_prompts.get_available_prompts())} 个")
        print(f"✅ Agent提示词: {len(agent_prompts.get_available_prompts())} 个")

        # 测试工具
        print("3. 测试基础工具...")
        from tools.calculator import CalculatorTool
        from tools.file_ops import FileOpsTool
        from tools.terminate import TerminateTool

        calculator = CalculatorTool()
        file_ops = FileOpsTool()
        terminate = TerminateTool()
        print(f"✅ 工具初始化成功: {[calculator.name, file_ops.name, terminate.name]}")

        print("\n✅ 所有基础功能测试通过!")

    except Exception as e:
        print(f"❌ 测试失败: {e}")


def main_cli():
    """命令行入口"""
    if len(sys.argv) < 2:
        # 默认交互模式
        if not check_requirements():
            return
        if not check_api_key():
            return
        asyncio.run(main())
        return

    command = sys.argv[1].lower()

    if command == "help":
        show_help()
    elif command == "demo":
        if not check_requirements():
            return
        if not check_api_key():
            return
        asyncio.run(demo())
    elif command == "example":
        if not check_requirements():
            return
        if not check_api_key():
            return
        asyncio.run(run_example())
    elif command == "test":
        if not check_requirements():
            return
        asyncio.run(run_test())
    else:
        print(f"❌ 未知命令: {command}")
        show_help()


if __name__ == "__main__":
    main_cli()

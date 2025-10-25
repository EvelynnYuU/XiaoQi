"""
CLI命令行入口点。

该模块提供了多Agent系统的命令行接口，
支持MCP、规划器和语音交互等多种Agent模式。
"""

from __future__ import annotations

import argparse
import asyncio
from pathlib import Path
from typing import Any, Dict, Optional, Type

from app.agents import LangChainMCPAgent, PlannerOverseerAgent
from app.agents.voice_agent import VoiceInteractionAgent
from app.config_loader import AppSettings, load_config


# Agent类型定义
AgentClass = Type[Any]

# Agent注册表：定义所有可用的Agent类型
AGENT_REGISTRY: Dict[str, AgentClass] = {
    "mcp": LangChainMCPAgent,          # MCP工具Agent
    "planner": PlannerOverseerAgent,    # 规划器Agent
    "voice": VoiceInteractionAgent,     # 语音交互Agent
}


def build_agent(agent_name: str, config_path: Optional[str]) -> Any:
    """
    构建指定类型的Agent实例。
    
    Args:
        agent_name: Agent名称（mcp、planner或voice）
        config_path: 配置文件路径（可选）
        
    Returns:
        Agent实例
    """
    # 从注册表获取Agent类，默认使用规划器Agent
    agent_cls: Type[Any] = AGENT_REGISTRY.get(agent_name, PlannerOverseerAgent)
    
    # 加载配置（如果提供）
    settings: Optional[AppSettings] = None
    if config_path:
        settings = load_config(Path(config_path))
    
    # 创建并返回Agent实例
    return agent_cls(settings=settings, config_file=config_path)


async def interactive_session(agent_name: str, config_path: Optional[str]) -> None:
    """
    启动交互式会话（用于MCP和规划器Agent）。
    
    该函数创建一个简单的命令行交互循环，
    用户可以输入文本指令，Agent处理后返回响应。
    
    Args:
        agent_name: Agent名称
        config_path: 配置文件路径（可选）
    """
    # 构建Agent
    agent = build_agent(agent_name, config_path)
    print(f"Agent ({agent_name})")
    print("输入 'exit' 退出程序。\n")

    try:
        while True:
            # 获取用户输入
            user_input = input("You> ").strip()
            
            # 忽略空输入
            if not user_input:
                continue
            
            # 检查退出命令
            if user_input.lower() in {"exit", "quit"}:
                break

            # 处理用户输入并获取响应
            response = await agent.arun(user_input)
            print(f"Agent> {response}\n")
    finally:
        # 清理资源
        await agent.aclose()


async def voice_session(config_path: Optional[str]) -> None:
    """
    启动语音交互会话。
    
    该函数创建一个语音交互循环，支持：
    1. 直接文本输入
    2. 语音文件输入（voice:filename格式）
    
    Args:
        config_path: 配置文件路径（可选）
    """
    # 创建语音Agent
    agent = VoiceInteractionAgent(config_file=config_path)
    await agent.setup()

    # 显示欢迎信息
    print("🎤 语音Agent已就绪！")
    print("语音交互模式。输入 'exit' 退出。")
    print("您可以直接输入文本或使用语音命令。\n")

    try:
        while True:
            # 获取用户输入（支持文本或语音）
            user_input = input("You (文本或 'voice:文件名.mp3')> ").strip()

            # 忽略空输入
            if not user_input:
                continue
            
            # 检查退出命令
            if user_input.lower() in {"exit", "quit"}:
                break

            # 检查是否为语音命令
            if user_input.startswith("voice:"):
                # 提取音频文件路径
                audio_file = user_input[6:].strip()
                
                # 验证文件是否存在
                if not Path(audio_file).exists():
                    print(f"❌ 音频文件未找到: {audio_file}")
                    continue

                # 处理语音输入
                print(f"🎤 正在处理语音输入: {audio_file}")
                response = await agent.process_voice_input(audio_file)
                print(f"🤖 Agent> {response}\n")

            else:
                # 处理常规文本输入
                response = await agent.arun(user_input)
                print(f"Agent> {response}\n")

    except KeyboardInterrupt:
        print("\n👋 再见！")
    finally:
        # 清理资源
        await agent.aclose()


def parse_args() -> argparse.Namespace:
    """
    解析命令行参数。
    
    支持的参数：
    - --agent: 选择Agent类型（mcp/planner/voice）
    - --config: 指定配置文件路径
    - --voice: 启用语音交互模式
    
    Returns:
        解析后的参数命名空间
    """
    parser = argparse.ArgumentParser(description="LangChain多Agent命令行接口")
    
    # Agent类型选择
    parser.add_argument(
        "--agent",
        default="planner",
        choices=sorted(AGENT_REGISTRY.keys()),
        help="Agent标识符（默认: planner）",
    )
    
    # 配置文件路径
    parser.add_argument(
        "--config",
        default=None,
        help="可选的TOML配置文件路径",
    )
    
    # 语音模式开关
    parser.add_argument(
        "--voice",
        action="store_true",
        help="启用语音交互模式（仅用于语音Agent）",
    )
    
    return parser.parse_args()


def main() -> None:
    """
    主入口函数。
    
    根据命令行参数启动相应的Agent会话：
    - 如果指定voice Agent或--voice标志，启动语音会话
    - 否则启动常规交互会话
    """
    # 解析命令行参数
    args = parse_args()
    
    try:
        # 根据Agent类型选择会话模式
        if args.agent == "voice" or args.voice:
            # 使用语音会话
            asyncio.run(voice_session(args.config))
        else:
            # 使用常规交互会话
            asyncio.run(interactive_session(args.agent, args.config))
    except KeyboardInterrupt:
        # 捕获Ctrl+C，优雅退出
        pass


# 程序入口点
if __name__ == "__main__":
    main()

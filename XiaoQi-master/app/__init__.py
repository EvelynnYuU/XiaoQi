"""
XiaoQi Agent - 顶层包。

该模块导出最常用的类和工具，使调用者可以直接从 ``app`` 导入，
而无需深入到子模块。

主要导出:
- AppSettings: 应用配置类
- LangChainMCPAgent: MCP工具Agent
- load_config: 配置加载函数

使用示例:
    from app import LangChainMCPAgent, load_config
    
    config = load_config()
    agent = LangChainMCPAgent(settings=config)
    await agent.setup()
    response = await agent.arun("打开百度首页")
"""

from app.agents import LangChainMCPAgent
from app.config_loader import AppSettings, load_config

__all__ = [
    "AppSettings",
    "LangChainMCPAgent",
    "load_config",
]

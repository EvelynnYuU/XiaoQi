"""
LLM工厂模块。

该模块提供创建LangChain OpenAI兼容聊天模型的工具函数。
支持豆包等OpenAI兼容接口。
"""

from __future__ import annotations

import os
from typing import Any, Dict, Optional

from langchain_openai import ChatOpenAI

from app.config_loader.models import LLMSettings


def create_chat_model(settings: LLMSettings, *, temperature: Optional[float] = None) -> ChatOpenAI:
    """
    创建OpenAI兼容的聊天模型实例，支持环境变量覆盖。
    
    该函数执行以下步骤：
    1. 从配置或环境变量获取API密钥
    2. 获取base_url和model配置
    3. 设置temperature参数
    4. 创建并返回ChatOpenAI实例
    
    环境变量优先级（从高到低）：
    - OPENAI_API_KEY: API密钥
    - OPENAI_BASE_URL: API基础URL
    - OPENAI_MODEL: 模型名称
    - OPENAI_TEMPERATURE: 温度参数
    
    Args:
        settings: LLM配置设置
        temperature: 温度参数覆盖（可选）
        
    Returns:
        ChatOpenAI实例，可用于LangChain Agent
        
    Raises:
        RuntimeError: 如果API密钥未配置
    """
    # 获取API密钥（优先使用配置，然后环境变量）
    api_key = settings.api_key or os.getenv("OPENAI_API_KEY")
    if isinstance(api_key, str):
        api_key = api_key.strip()
    if not api_key:
        raise RuntimeError("OPENAI_API_KEY 是聊天模型所必需的。请在config.toml中设置或使用环境变量。")

    # 获取基础URL（支持豆包等兼容接口）
    base_url = settings.base_url or os.getenv("OPENAI_BASE_URL")
    if isinstance(base_url, str):
        base_url = base_url.strip() or None
    
    # 获取模型名称（环境变量优先）
    model = os.getenv("OPENAI_MODEL", settings.model)
    if isinstance(model, str):
        model = model.strip() or settings.model

    # 处理温度参数
    if temperature is None:
        # 尝试从环境变量获取
        env_temperature = os.getenv("OPENAI_TEMPERATURE")
        if env_temperature:
            try:
                temperature = float(env_temperature)
            except ValueError:
                temperature = None
    if temperature is None:
        temperature = 0.0  # 默认温度为0（更确定性）

    # 构建客户端参数
    client_kwargs: Dict[str, Any] = {
        "api_key": api_key,
        "model": model,
        "temperature": temperature,
    }

    # 添加base_url（如果配置了）
    if base_url:
        client_kwargs["base_url"] = base_url

    # 创建并返回ChatOpenAI实例
    return ChatOpenAI(**client_kwargs)

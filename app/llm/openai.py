"""Utilities for creating LangChain OpenAI-compatible chat models."""

from __future__ import annotations

import os
from typing import Any, Dict, Optional

from langchain_openai import ChatOpenAI

from app.config_loader.models import LLMSettings


def create_chat_model(settings: LLMSettings, *, temperature: Optional[float] = None) -> ChatOpenAI:
    """Instantiate a ChatOpenAI client with environment overrides."""
    api_key = settings.api_key or os.getenv("OPENAI_API_KEY")
    if isinstance(api_key, str):
        api_key = api_key.strip()
    if not api_key:
        raise RuntimeError("OPENAI_API_KEY is required for the chat model.")

    base_url = settings.base_url or os.getenv("OPENAI_BASE_URL")
    if isinstance(base_url, str):
        base_url = base_url.strip() or None
    model = os.getenv("OPENAI_MODEL", settings.model)
    if isinstance(model, str):
        model = model.strip() or settings.model

    if temperature is None:
        env_temperature = os.getenv("OPENAI_TEMPERATURE")
        if env_temperature:
            try:
                temperature = float(env_temperature)
            except ValueError:
                temperature = None
    if temperature is None:
        temperature = 0.0

    client_kwargs: Dict[str, Any] = {
        "api_key": api_key,
        "model": model,
        "temperature": temperature,
    }

    if base_url:
        client_kwargs["base_url"] = base_url

    return ChatOpenAI(**client_kwargs)

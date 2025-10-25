"""Top-level package for the app project.

This module exposes the most commonly used classes and utilities so callers
can import them directly from ``app`` when embedding the package.
"""

from app.agents import LangChainMCPAgent
from app.config_loader import AppSettings, load_config

__all__ = [
    "AppSettings",
    "LangChainMCPAgent",
    "load_config",
]

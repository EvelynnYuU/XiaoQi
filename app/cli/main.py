"""CLI entry point for the app automation CLI."""

from __future__ import annotations

import argparse
import asyncio
from pathlib import Path
from typing import Any, Dict, Optional, Type

from app.agents import LangChainMCPAgent, LocalToolsAgent, PlannerOverseerAgent
from app.config_loader import AppSettings, load_config


AgentClass = Type[Any]

AGENT_REGISTRY: Dict[str, AgentClass] = {
    "local": LocalToolsAgent,
    "mcp": LangChainMCPAgent,
    "planner": PlannerOverseerAgent,
}


def build_agent(agent_name: str, config_path: Optional[str]) -> Any:
    agent_cls: Type[Any] = AGENT_REGISTRY.get(agent_name, PlannerOverseerAgent)
    settings: Optional[AppSettings] = None
    if config_path:
        settings = load_config(Path(config_path))
    return agent_cls(settings=settings, config_file=config_path)


async def interactive_session(agent_name: str, config_path: Optional[str]) -> None:
    agent = build_agent(agent_name, config_path)
    print(f"Agent ({agent_name})")
    print("Type 'exit' to quit.\n")

    try:
        while True:
            user_input = input("You> ").strip()
            if not user_input:
                continue
            if user_input.lower() in {"exit", "quit"}:
                break

            response = await agent.arun(user_input)
            print(f"Agent> {response}\n")
    finally:
        await agent.aclose()


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="LangChain multi-agent CLI")
    parser.add_argument(
        "--agent",
        default="planner",
        choices=sorted(AGENT_REGISTRY.keys()),
        help="Agent identifier (default: planner)",
    )
    parser.add_argument(
        "--config",
        default=None,
        help="Optional path to a configuration TOML file",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    try:
        asyncio.run(interactive_session(args.agent, args.config))
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()

"""Planner agent orchestrating the existing MCP agent."""

from __future__ import annotations

import asyncio
import json
from pathlib import Path
from typing import Callable, Dict, Optional, Tuple

from langchain_core.messages import AIMessage, BaseMessage, HumanMessage, SystemMessage

from app.config_loader import AppSettings, load_config
from app.config_loader.loader import ROOT_DIR
from app.llm import create_chat_model
from .local_agent import LocalToolsAgent
from .mcp_agent import LangChainMCPAgent


class BaseWorkerAgent:
    async def setup(self) -> None:  # pragma: no cover - interface placeholder
        raise NotImplementedError

    async def arun(self, user_input: str) -> str:  # pragma: no cover
        raise NotImplementedError

    async def aclose(self) -> None:  # pragma: no cover
        raise NotImplementedError

    @property
    def tool_provider(self):  # pragma: no cover
        raise NotImplementedError


DEFAULT_PLANNER_SUPERVISOR_PROMPT = (
    '''
    You are the planning supervisor for an MCP automation worker. Analyse the goal,
    decide which MCP tool is required for each step, and emit commands using the 
    following protocol:\n"
    - ACTION: <tool_name> | <json_arguments> | <short reason>\n
    - FINAL: <succinct summary for the user once all actions are complete>\n
    Rules:\n
    1. Respond with exactly one line per turn starting with ACTION or FINAL.\n
    2. Every ACTION must reference a tool from the catalog verbatim.\n
    3. <json_arguments> must be valid JSON (use {} if no arguments are needed).\n
    4. Include all required arguments listed in the tool catalog.\n
    5. Avoid FINAL until observations confirm the actions succeeded.\n
    When the goal requires local filesystem actions (read/write/list files), use the `file_ops` tool provided by the local worker.\n
    When the goal requires browser actions(navigate_page/new_page/click/fill): \n
    1. Use 'new_page' as the first ACTION.
    2. Before 'click' or 'fill' use 'take_snapshot' to confirm 'u_id'.
    
    Example: ACTION: new_page | {\"url\": \"https://example.com\"} | open target site
    '''
)


WorkerFactory = Callable[[AppSettings, Optional[str], Path], BaseWorkerAgent]


class PlannerOverseerAgent:
    """Iteratively generates commands for the MCP agent until the goal is satisfied."""

    def __init__(
        self,
        settings: Optional[AppSettings] = None,
        *,
        config_file: Optional[str] = None,
        root_dir: Path = ROOT_DIR,
        worker_factories: Optional[Dict[str, WorkerFactory]] = None,
    ) -> None:
        config_path = None if config_file is None else Path(config_file)
        self.settings = settings or load_config(config_path)

        self.root_dir = root_dir
        self.worker_factories: Dict[str, WorkerFactory] = worker_factories or self._default_worker_factories()
        self.config_file = config_file
        self._workers: Dict[str, BaseWorkerAgent] = {}
        self._tool_worker_map: Dict[str, str] = {}
        self._active_worker_key = "mcp"
        self.planner_llm = create_chat_model(
            self.settings.llm, temperature=self.settings.agent.temperature
        )

        self.max_steps = getattr(self.settings.agent, "planner_max_steps", 6) or 6
        planner_prompt = getattr(self.settings.agent, "planner_prompt", None)
        self.planner_prompt = planner_prompt or DEFAULT_PLANNER_SUPERVISOR_PROMPT
        self.action_delay = max(
            0.0, getattr(self.settings.agent, "planner_action_delay", 1.0)
        )

    async def setup(self) -> None:
        await self._ensure_worker(self._active_worker_key)

    async def arun(self, user_input: str) -> str:
        await self.setup()

        for key in self.worker_factories.keys():
            await self._ensure_worker(key)
        self._rebuild_tool_routing()

        worker = self._workers[self._active_worker_key]
        provider_error = getattr(worker.tool_provider, "setup_error", None)
        if provider_error:
            return (
                "无法调用 MCP 自动化工具："
                f"{provider_error}. 请检查网络或手动执行该任务。"
            )

        tool_catalog = self._build_tool_catalog()

        normalized_goal = self._normalize_goal(user_input)

        plan_history: list[BaseMessage] = [
            SystemMessage(content=self.planner_prompt),
            SystemMessage(content=tool_catalog),
            HumanMessage(
                content=(
                    "Goal: {goal}\n"
                    "Provide iterative ACTION commands for the worker agent. "
                    "After each command you will receive an Observation.\n"
                    "Respond with FINAL when the goal is achieved.\n"
                    "Remember: reply with exactly one line per turn starting with "
                    "ACTION or FINAL."
                ).format(goal=normalized_goal)
            ),
            SystemMessage(content="所有 FINAL 响应必须使用简体中文，无需最后一步实际做了什么。"),
        ]

        observation: Optional[str] = None

        for step in range(1, self.max_steps + 1):
            planner_response = await self.planner_llm.ainvoke(plan_history)
            plan_history.append(planner_response)

            planner_text = _message_to_text(planner_response)
            log_text = planner_text.strip() if planner_text else "<empty response>"
            print(
                f"[Planner] Step {step} -> {log_text}",
                flush=True,
            )
            if not planner_text:
                observation = "Planner returned an empty response."
                plan_history.append(HumanMessage(content=f"Observation: {observation}"))
                continue

            normalized = planner_text.strip()
            upper = normalized.upper()

            if upper.startswith("FINAL:"):
                summary = normalized[len("FINAL:") :].strip()
                if not summary:
                    summary = observation or "No summary provided."
                return summary

            if upper.startswith("ACTION:"):
                command = normalized[len("ACTION:") :].strip()
                if not command:
                    observation = "Planner produced an empty ACTION."
                else:
                    observation = await self._execute_action(command)
                plan_history.append(HumanMessage(content=f"Observation: {observation}"))
                continue

            observation = (
                "Planner response did not start with ACTION or FINAL. Please follow the "
                "specified format."
            )
            plan_history.append(HumanMessage(content=f"Observation: {observation}"))

        return observation or "Planner stopped without producing a final answer."

    async def aclose(self) -> None:
        for agent in self._workers.values():
            await agent.aclose()
        self._workers.clear()

    async def _ensure_worker(self, key: str) -> None:
        if key in self._workers:
            return

        factory = self.worker_factories.get(key)
        if not factory:
            raise ValueError(f"No worker factory registered for key '{key}'")

        worker = factory(self.settings, self.config_file, self.root_dir)
        await worker.setup()
        self._workers[key] = worker

    async def _resolve_worker_for_tool(self, tool_name: str) -> BaseWorkerAgent:
        key = self._tool_worker_map.get(tool_name)
        if not key:
            if tool_name == "file_ops" and "local" in self.worker_factories:
                key = "local"
            else:
                key = self._active_worker_key
        await self._ensure_worker(key)
        return self._workers[key]

    def _rebuild_tool_routing(self) -> None:
        mapping: Dict[str, str] = {}
        for key, worker in self._workers.items():
            try:
                tools = worker.tool_provider.get_tools()
            except Exception:
                continue
            for tool in tools:
                mapping[tool.name] = key
        self._tool_worker_map = mapping

    def _default_worker_factories(self) -> Dict[str, WorkerFactory]:
        return {
            "mcp": lambda settings, cfg, root: LangChainMCPAgent(
                settings=settings, config_file=cfg
            ),
            "local": lambda settings, cfg, root: LocalToolsAgent(
                settings=settings, config_file=cfg, root_dir=root
            ),
        }

    async def _execute_action(self, command: str) -> str:
        try:
            tool_name, args, reason = self._parse_action(command)
        except ValueError as exc:
            return f"Invalid ACTION format: {exc}"

        worker = await self._resolve_worker_for_tool(tool_name)
        tool = worker.tool_provider.get_tool(tool_name)
        if not tool:
            return f"Tool '{tool_name}' is not available. Replan with a valid tool."

        args = self._normalise_tool_args(tool_name, args)

        schema_fields = getattr(getattr(tool, "args_schema", None), "model_fields", {})
        missing = [
            name
            for name, field in schema_fields.items()
            if field.is_required() and name not in args
        ]
        if missing:
            return f"Tool '{tool_name}' missing required arguments: {missing}."

        print(
            f"[Planner] ACTION -> {tool_name} | args={args} | reason={reason}",
            flush=True,
        )

        try:
            result = await tool.ainvoke(args)
        except Exception as exc:  # pragma: no cover - runtime tool errors
            print(
                f"[Planner] RESULT <- {tool_name} FAILED: {exc}",
                flush=True,
            )
            return f"Tool '{tool_name}' failed with error: {exc}"

        await asyncio.sleep(self.action_delay)

        output = str(result).strip() or "Tool executed without textual output."
        message = f"[{tool_name}]"
        if reason:
            message += f" ({reason})"
        message += f" -> {output}"

        print(f"[Planner] RESULT <- {tool_name} OK", flush=True)
        return message

    def _parse_action(self, command: str) -> Tuple[str, dict, str]:
        parts = [part.strip() for part in command.split("|")]
        if not parts or not parts[0]:
            raise ValueError("missing tool name")

        tool_name = parts[0]
        args_chunk = parts[1] if len(parts) > 1 else "{}"
        reason = parts[2] if len(parts) > 2 else ""

        try:
            args = json.loads(args_chunk) if args_chunk else {}
            if not isinstance(args, dict):
                raise ValueError("arguments JSON must decode to an object")
        except json.JSONDecodeError as exc:
            raise ValueError(f"invalid JSON arguments: {exc}") from exc

        return tool_name, args, reason

    def _normalise_tool_args(self, tool_name: str, args: dict) -> dict:
        """Coerce tool arguments into expected shapes for common tools."""
        if tool_name != "evaluate_script":
            return args

        payload = args.get("args")
        if payload is None:
            return args

        normalised = []

        if isinstance(payload, dict):
            for key, value in payload.items():
                normalised.append({"name": key, "value": value})
        elif isinstance(payload, list):
            for item in payload:
                if isinstance(item, dict):
                    if "name" in item and "value" in item:
                        normalised.append(item)
                    elif len(item) == 1:
                        k, v = next(iter(item.items()))
                        normalised.append({"name": k, "value": v})
                    else:
                        normalised.append(item)
                else:
                    normalised.append({"value": item})
        else:
            normalised.append({"value": payload})

        args = dict(args)
        args["args"] = normalised
        return args

    def _normalize_goal(self, goal: str) -> str:
        lowered = goal.strip().lower()
        if "播放" in lowered or "歌" in lowered or "音乐" in lowered or "歌曲" in lowered:
            return f"Use https://music.apple.com/cn/ to achieve：{goal}, and confirm teh last ACTION is 'click' play button"
        return goal

    def _build_tool_catalog(self) -> str:
        usage_hints = {
            "navigate_page": "Always follow with take_snapshot before issuing fill/click actions so you have fresh element uids.",
            "take_snapshot": "Run this whenever the DOM changes; every fill/click must reference uids from the latest snapshot.",
            "click": "Click (focus) the target before filling or submitting. Provide the uid from the latest snapshot; if the element is missing take_snapshot again.",
            "fill": "Use the uid from the latest snapshot, 'press_key' Enter or 'click' the submit button afterwards to complete searches.",
            "hover": "Requires a valid uid from the latest snapshot; take_snapshot if unsure."
        }
        entries = []
        for key, worker in self._workers.items():
            try:
                tools = worker.tool_provider.get_tools()
            except Exception:
                tools = []

            if not tools:
                continue

            entries.append(f"Worker '{key}' tools:")
            for tool in tools:
                description = getattr(tool, "description", "") or "No description provided."
                schema_fields = getattr(getattr(tool, "args_schema", None), "model_fields", {})
                required = [name for name, field in schema_fields.items() if field.is_required()]
                optional = [name for name, field in schema_fields.items() if not field.is_required()]
                schema_summary = ""
                if required or optional:
                    parts = []
                    if required:
                        parts.append(f"required: {', '.join(required)}")
                    if optional:
                        parts.append(f"optional: {', '.join(optional)}")
                    schema_summary = " (" + "; ".join(parts) + ")"

                hint = usage_hints.get(tool.name)
                if hint:
                    description = f"{description} Hint: {hint}"

                entries.append(f"- {tool.name}{schema_summary}: {description}")

        if not entries:
            return "Tool catalog: no tools available."
        return "Tool catalog:\n" + "\n".join(entries)


def _message_to_text(message: BaseMessage) -> str:
    if isinstance(message, AIMessage):
        content = message.content
    else:
        content = getattr(message, "content", "")

    if isinstance(content, str):
        return content.strip()

    parts = []
    for item in content or []:
        if isinstance(item, dict) and item.get("type") == "text":
            value = item.get("text", "")
            if value:
                parts.append(value)
    return "\n".join(parts).strip()

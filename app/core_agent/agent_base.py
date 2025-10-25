"""Reusable LangChain agent classes with pluggable tool providers."""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
import json
import re
from typing import Any, Dict, List, Optional, Sequence, Tuple

from langchain_core.messages import (
    AIMessage,
    BaseMessage,
    HumanMessage,
    SystemMessage,
    ToolMessage,
)
from langchain_openai import ChatOpenAI
from langchain.tools import BaseTool


class BaseToolProvider(ABC):
    """Abstract base class for providing LangChain tools."""

    @abstractmethod
    async def setup(self) -> None:
        """Prepare the provider (e.g., establish connections)."""

    @abstractmethod
    def get_tools(self) -> List[BaseTool]:
        """Return the list of available tools."""

    @abstractmethod
    def get_tool(self, name: str) -> Optional[BaseTool]:
        """Return a tool by name if it exists."""

    @abstractmethod
    async def aclose(self) -> None:
        """Release any resources held by the provider."""


class LangChainToolAgent:
    """General-purpose LangChain agent driven by a tool provider."""

    def __init__(
        self,
        *,
        llm: ChatOpenAI,
        system_prompt: str,
        tool_provider: BaseToolProvider,
        max_tool_iterations: int = 5,
    ) -> None:
        self.llm = llm
        self.system_prompt = system_prompt
        self.tool_provider = tool_provider
        self.max_tool_iterations = max_tool_iterations

        self.history: List[BaseMessage] = []
        self.llm_with_tools: Optional[ChatOpenAI] = None
        self._tool_map: Dict[str, BaseTool] = {}
        self._require_tool_usage = False

    async def setup(self) -> None:
        """Initialise the tool provider and bind tools to the LLM."""
        if self.llm_with_tools:
            return

        await self.tool_provider.setup()

        tools = self.tool_provider.get_tools()
        self._tool_map = {tool.name: tool for tool in tools}
        self.llm_with_tools = self.llm.bind_tools(tools)
        self._require_tool_usage = bool(tools)

        # Prime conversation with system prompt
        if self.system_prompt:
            self.history.append(SystemMessage(content=self.system_prompt))

        provider_error = getattr(self.tool_provider, "setup_error", None)

        if tools:
            overview_lines = []
            for tool in tools:
                description = getattr(tool, "description", "") or "No description provided."
                overview_lines.append(f"- {tool.name}: {description}")

            guidance = (
                "Tool awareness:\n"
                "1. Analyse each user request and decide whether an MCP tool is required.\n"
                "2. If the task involves browsing, external data, or environment interaction, you MUST call a tool before answering.\n"
                "3. After tool usage, summarise the result for the user.\n"
                "Available tools:\n"
                + "\n".join(overview_lines)
            )
            self.history.append(SystemMessage(content=guidance))
        elif provider_error:
            self.history.append(
                SystemMessage(
                    content=(
                        "Tool initialization warning: the MCP tool provider is unavailable. "
                        "Explain the limitation to the user before suggesting alternatives.\n"
                        f"Details: {provider_error}"
                    )
                )
            )
        else:
            self.history.append(
                SystemMessage(
                    content=(
                        "Tool initialization warning: no MCP tools are available. "
                        "Inform the user that automated actions cannot be performed and offer guidance."
                    )
                )
            )

    async def arun(self, user_input: str) -> str:
        """Execute a single turn of the agent."""
        await self.setup()
        assert self.llm_with_tools is not None

        self.history.append(HumanMessage(content=user_input))

        used_tool = False

        for iteration in range(1, self.max_tool_iterations + 1):
            response = await self.llm_with_tools.ainvoke(self.history)
            if not isinstance(response, AIMessage):
                response = AIMessage(content=str(response))
            self.history.append(response)

            tool_calls = response.tool_calls or []
            if not tool_calls:
                text_preview = _extract_text(response) or "<no text>"
                print(
                    f"[ToolAgent] Iteration {iteration}: LLM response without tool -> {text_preview}",
                    flush=True,
                )
                tool_reference = self._detect_tool_reference(text_preview)
                inline_call = self._parse_inline_tool_call(text_preview, tool_reference)
                if inline_call:
                    inline_tool_name, inline_args = inline_call
                    print(
                        f"[ToolAgent] Iteration {iteration}: auto-invoking '{inline_tool_name}' with args {inline_args}.",
                        flush=True,
                    )
                    tool_output = await self._invoke_tool_by_name(inline_tool_name, inline_args)
                    self.history.append(
                        ToolMessage(content=str(tool_output), tool_call_id=f"inline-{iteration}")
                    )
                    used_tool = True
                    continue
                if not self._require_tool_usage:
                    print(
                        f"[ToolAgent] Iteration {iteration}: no tools required; returning final response.",
                        flush=True,
                    )
                    return _extract_text(response)
                if used_tool:
                    print(
                        f"[ToolAgent] Iteration {iteration}: returning final response after tool usage.",
                        flush=True,
                    )
                    return _extract_text(response)

                if tool_reference:
                    reminder = (
                        f"You mentioned the tool '{tool_reference}' in text but did not invoke it. "
                        "Use the structured tool-call interface now; respond only with a tool call until one succeeds."
                    )
                else:
                    reminder = (
                        "Reminder: You must invoke one of the available tools before "
                        "providing the final answer. Identify the appropriate tool and "
                        "call it now."
                    )
                print(
                    f"[ToolAgent] Iteration {iteration}: no tool calls yet; issuing reminder.",
                    flush=True,
                )
                self.history.append(SystemMessage(content=reminder))
                continue

            for call in tool_calls:
                tool_name = call.get("name")
                tool_id = call.get("id")
                tool_args = call.get("args", {}) or {}

                tool = self.tool_provider.get_tool(tool_name or "")
                if not tool:
                    tool_output = f"Requested tool '{tool_name}' is unavailable."
                    print(
                        f"[ToolAgent] Iteration {iteration}: tool '{tool_name}' unavailable.",
                        flush=True,
                    )
                else:
                    try:
                        tool_output = await tool.ainvoke(tool_args)
                        print(
                            f"[ToolAgent] Iteration {iteration}: tool '{tool_name}' with args {tool_args} succeeded.",
                            flush=True,
                        )
                    except Exception as exc:  # pragma: no cover - logs runtime issues
                        tool_output = f"Tool '{tool_name}' raised error: {exc}"
                        print(
                            f"[ToolAgent] Iteration {iteration}: tool '{tool_name}' with args {tool_args} failed with {exc!r}.",
                            flush=True,
                        )

                self.history.append(
                    ToolMessage(content=str(tool_output), tool_call_id=tool_id or "")
                )
                used_tool = True

        raise RuntimeError("Exceeded maximum tool iterations without final answer.")

    async def aclose(self) -> None:
        """Clean up resources."""
        await self.tool_provider.aclose()
        self.llm_with_tools = None
        self._tool_map = {}
        self._require_tool_usage = False

    async def _invoke_tool_by_name(self, name: str, args: Dict[str, Any]) -> str:
        tool = self.tool_provider.get_tool(name)
        if not tool:
            return f"Requested tool '{name}' is unavailable."
        result = await tool.ainvoke(args)
        text = str(result).strip()
        return text or f"Tool '{name}' completed without textual output."

    def _parse_inline_tool_call(
        self, text: str, tool_name: Optional[str]
    ) -> Optional[Tuple[str, Dict[str, Any]]]:
        if not text:
            return None

        pattern = re.compile(r"```(?:json)?\s*(\{.*?\})\s*```", re.DOTALL)
        match = pattern.search(text)
        if match:
            payload = match.group(1)
        else:
            brace = re.search(r"\{.*\}", text, re.DOTALL)
            if not brace:
                return None
            payload = brace.group(0)

        try:
            data = json.loads(payload)
        except json.JSONDecodeError:
            return None

        if not isinstance(data, dict):
            return None

        candidates: List[Tuple[str, BaseTool]]
        if tool_name:
            tool = self.tool_provider.get_tool(tool_name)
            candidates = [(tool_name, tool)] if tool else []
        else:
            candidates = list(self._tool_map.items())

        for candidate_name, tool in candidates:
            if not tool:
                continue

            args_schema = getattr(tool, "args_schema", None)
            validator = getattr(args_schema, "model_validate", None)
            if callable(validator):
                try:
                    validated = validator(data)  # type: ignore[misc]
                except Exception:
                    continue
                return candidate_name, validated.model_dump()
            return candidate_name, data

        return None

    def _detect_tool_reference(self, text: str) -> Optional[str]:
        lowered = text.lower()
        for name in self._tool_map.keys():
            if name and name.lower() in lowered:
                return name
        return None


@dataclass(frozen=True)
class AgentRole:
    """Configuration describing a single agent role in a multi-role loop."""

    name: str
    system_prompt: str
    tool_provider: BaseToolProvider
    max_tool_iterations: int = 5


@dataclass
class _RoleExecutionState:
    """Internal execution state for an agent role."""

    role: AgentRole
    llm_with_tools: ChatOpenAI
    tool_map: Dict[str, BaseTool]


class MultiRoleReActAgent:
    """Coordinates multiple LangChain roles using a shared ReAct loop."""

    def __init__(
        self,
        *,
        llm: ChatOpenAI,
        roles: Sequence[AgentRole],
        global_system_prompt: Optional[str] = None,
        max_turns: int = 10,
    ) -> None:
        if not roles:
            raise ValueError("At least one role must be defined for MultiRoleReActAgent.")

        self.llm = llm
        self.roles: List[AgentRole] = list(roles)
        self.global_system_prompt = global_system_prompt
        self.max_turns = max_turns

        self._role_states: Dict[str, _RoleExecutionState] = {}
        self._role_order: List[str] = [role.name for role in self.roles]

        self.shared_history: List[BaseMessage] = []
        self._tool_overview_added = False
        self._tool_reminders: Dict[str, int] = {role.name: 0 for role in self.roles}
        if self.global_system_prompt:
            self.shared_history.append(SystemMessage(content=self.global_system_prompt))

    async def setup(self) -> None:
        """Initialise tool providers for each role and bind their tools."""
        for role in self.roles:
            if role.name in self._role_states:
                continue

            await role.tool_provider.setup()
            tools = role.tool_provider.get_tools()
            tool_map = {tool.name: tool for tool in tools}
            llm_with_tools = self.llm.bind_tools(tools)

            self._role_states[role.name] = _RoleExecutionState(
                role=role,
                llm_with_tools=llm_with_tools,
                tool_map=tool_map,
            )
            self._tool_reminders[role.name] = 0

        self._append_tool_overview()

    async def arun(self, user_input: str) -> str:
        """Run a multi-role turn and return the first final answer."""
        await self.setup()
        self.shared_history.append(HumanMessage(content=user_input))

        last_tool_output: Optional[str] = None

        for _ in range(self.max_turns):
            for index, role_name in enumerate(self._role_order):
                state = self._role_states[role_name]
                is_terminal = index == len(self._role_order) - 1
                final_response, last_tool_output = await self._execute_role_turn(
                    state, is_terminal, last_tool_output
                )
                if final_response is not None:
                    return final_response

        if last_tool_output:
            return last_tool_output

        raise RuntimeError("Exceeded maximum turns without a final response.")

    async def _execute_role_turn(
        self,
        state: _RoleExecutionState,
        is_terminal_role: bool,
        last_tool_output: Optional[str],
    ) -> tuple[Optional[str], Optional[str]]:
        role = state.role

        for _ in range(role.max_tool_iterations):
            ai_message = await state.llm_with_tools.ainvoke(
                self._compose_messages_for_role(role)
            )
            if not isinstance(ai_message, AIMessage):
                ai_message = AIMessage(
                    content=str(ai_message),
                    additional_kwargs={"agent": role.name},
                )
            else:
                ai_message.additional_kwargs.setdefault("agent", role.name)

            ai_message.name = role.name
            self.shared_history.append(ai_message)

            tool_calls = ai_message.tool_calls or []
            if not tool_calls:
                if is_terminal_role:
                    text = _extract_text(ai_message)
                    if last_tool_output:
                        if text:
                            self._tool_reminders[role.name] = 0
                            return text, last_tool_output
                        return last_tool_output, last_tool_output
                    reminder_count = self._tool_reminders.get(role.name, 0)
                    if reminder_count < role.max_tool_iterations:
                        self._tool_reminders[role.name] = reminder_count + 1
                        self.shared_history.append(
                            SystemMessage(
                                content=(
                                    "Execution reminder: you must call at least one MCP tool "
                                    "before delivering the final answer. Select an appropriate "
                                    "tool and invoke it now."
                                ),
                                additional_kwargs={"agent": role.name},
                            )
                        )
                        continue
                    return (
                        "Execution ended without tool output; no MCP tool was invoked.",
                        last_tool_output,
                    )
                return None, last_tool_output

            for call in tool_calls:
                tool_output = await self._invoke_tool(state, call)
                tool_message = ToolMessage(
                    content=str(tool_output),
                    tool_call_id=call.get("id") or "",
                    additional_kwargs={"agent": role.name},
                )
                self.shared_history.append(tool_message)
                if tool_output:
                    last_tool_output = tool_output
                    self._tool_reminders[role.name] = 0

        raise RuntimeError(
            f"Role '{role.name}' exceeded maximum tool iterations without final answer."
        )

    def _append_tool_overview(self) -> None:
        if self._tool_overview_added:
            return

        summaries: List[str] = []
        for state in self._role_states.values():
            if not state.tool_map:
                continue

            entries: List[str] = []
            for tool in state.tool_map.values():
                description = getattr(tool, "description", "") or "No description provided."
                entries.append(f"- {tool.name}: {description}")

            if entries:
                summaries.append(
                    f"Role '{state.role.name}' can access the following tools:\n"
                    + "\n".join(entries)
                )

        if summaries:
            overview = "Tool inventory:\n" + "\n\n".join(summaries)
            self.shared_history.append(SystemMessage(content=overview))
            self._tool_overview_added = True

    def _compose_messages_for_role(self, role: AgentRole) -> List[BaseMessage]:
        messages: List[BaseMessage] = []
        if role.system_prompt:
            messages.append(
                SystemMessage(
                    content=role.system_prompt,
                    additional_kwargs={"agent": role.name},
                )
            )
        messages.extend(self.shared_history)
        return messages

    async def _invoke_tool(self, state: _RoleExecutionState, call: Dict) -> str:
        tool_name = call.get("name") or ""
        tool_args = call.get("args", {}) or {}

        tool = state.tool_map.get(tool_name)
        if not tool:
            return f"Requested tool '{tool_name}' is unavailable."

        result = await tool.ainvoke(tool_args)
        text = str(result).strip()
        if not text:
            return f"Tool '{tool_name}' completed without textual output."
        return text

    async def aclose(self) -> None:
        """Release resources for all roles and reset shared state."""
        for state in self._role_states.values():
            await state.role.tool_provider.aclose()

        self._role_states = {}
        self.shared_history = []
        if self.global_system_prompt:
            self.shared_history.append(SystemMessage(content=self.global_system_prompt))


def _extract_text(message: AIMessage) -> str:
    """Extract plain text from an AIMessage."""
    content = message.content
    if isinstance(content, str):
        return content.strip()

    parts: List[str] = []
    for item in content:
        if isinstance(item, dict) and item.get("type") == "text":
            value = item.get("text", "")
            if value:
                parts.append(value)
    return "\n".join(parts).strip()

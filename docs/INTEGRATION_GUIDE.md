# Integration Guide

This document describes the key extension points for the **app** automation stack so you can add new agents, MCP tools, or alternative providers without breaking the existing workflow.

## 1. Configuration Layer

### 1.1 `config/config_template.toml`
Copy this file to `config/config.toml` and populate:

- `[agent]`
  - `system_prompt`: Base prompt for the MCP worker.
  - `planner_prompt`: Optional override for planner instructions.
  - `planner_max_steps`: Maximum ACTION iterations per task.
  - `planner_action_delay`: Seconds to wait between tool actions.
  - `temperature`: Optional LLM temperature override.
  - `max_tool_iterations`: Worker retry loops per turn.
- `[llm]`
  - `model`, `base_url`, `api_key`: OpenAI-compatible settings (read from env if omitted).
- `[mcp]`
  - `command`, `args`, `config_file`, `default_server`: Launch information.
  - Chrome DevTools options like `browser_url`, `ws_endpoint`, `chrome_args`, etc.

### 1.2 Loading Settings
`AppSettings` is defined in `app/config_loader/models.py`. Use:

```python
from app.config_loader import load_config

settings = load_config()  # auto-discovers config/config.toml
```

## 2. LLM Factory (`app/llm/openai.py`)

`create_chat_model(settings, *, temperature=None)` constructs a `ChatOpenAI` client.
- Reads API key, model, base URL from settings/env.
- Temperature defaults to `agent.temperature` or 0.0.

To use a different backend, add a new factory here and conditionally build the client.

## 3. Core Agent Loop

### 3.1 `LangChainToolAgent`
Location: `app/core_agent/agent_base.py`

Responsibilities:
- Bind tools from a `BaseToolProvider`.
- Maintain conversation history.
- Enforce tool usage (when available) before returning a final answer.
- Log tool invocation status for debugging.

Constructor parameters:
- `llm`: LangChain LLM (must support `.bind_tools`).
- `system_prompt`: Worker system prompt.
- `tool_provider`: implements `BaseToolProvider`.
- `max_tool_iterations`: maximum loops per user turn.

Key method:
```python
await LangChainToolAgent.arun(user_input: str) -> str
```

### 3.2 `MultiRoleReActAgent`
Retained for future multi-role orchestration. It coordinates multiple roles (`AgentRole`) sharing a history. No current CLI entry point uses it, but you can build multi-role agents by:

```python
from app.core_agent import AgentRole, MultiRoleReActAgent
```

## 4. Tool Providers

### 4.1 `BaseToolProvider`
Abstract base in `app/core_agent/agent_base.py`:
- `setup()`, `get_tools()`, `get_tool(name)`, `aclose()`.

### 4.2 `MCPToolProvider`
Location: `app/providers/mcp/tool_provider.py`

Features:
- Launches Chrome DevTools MCP via `MCPProcessClient`.
- Converts MCP tool schemas into Pydantic models with `schema_utils.build_args_model`.
- Handles connection failures gracefully (`setup_error` property).

### 4.3 Adding New Providers
To add another provider (e.g. REST APIs):
1. Subclass `BaseToolProvider`.
2. Implement `setup` (load tool metadata), `get_tools`, `get_tool`, `aclose`.
3. Return LangChain-compatible `BaseTool` instances (see `MCPStructuredTool` in the same file).
4. Wire into a custom agent (see section 5).

## 5. Agents

### 5.1 MCP Worker (`LangChainMCPAgent`)
Path: `app/agents/mcp_agent.py`
- Wraps `LangChainToolAgent` with the MCP tool provider.
- Respects `max_tool_iterations` and `temperature`.

Usage:
```python
from app.agents import LangChainMCPAgent

agent = LangChainMCPAgent()
await agent.setup()
response = await agent.arun("your command")
await agent.aclose()
```

### 5.2 Planner Overseer (`PlannerOverseerAgent`)
Path: `app/agents/planner_overseer_agent.py`

Workflow:
1. Normalizes user goals (adds YouTube hint for music playback).
2. Planner LLM iteratively emits `ACTION` commands (`ACTION: <tool> | <json> | <reason>`).
3. Each action is executed directly against the MPC tool provider, with schema validation and logging.
4. Observations are fed back until `FINAL` is returned or `planner_max_steps` is reached.

Extending Planner Behaviour:
- Update `_normalize_goal` to inject other task hints.
- Adjust `_normalise_tool_args` for new tool schemas.
- Add additional ACTION transformations before tool execution.

### 5.3 Adding a Custom Agent
1. Create `app/agents/my_agent.py` implementing async `setup`, `arun`, `aclose`.
2. Instantiate required providers/LLMs within the constructor.
3. Export from `app/agents/__init__.py`.
4. Register in `app/cli/main.py` via `AGENT_REGISTRY`.

## 6. CLI (`app/cli/main.py`)

The CLI exposes two agents:
- `planner` (default) → `PlannerOverseerAgent`.
- `mcp` → `LangChainMCPAgent`.

Use:
```bash
uv run app --agent planner --config path/to/config.toml
uv run app --agent mcp
```

To add a new CLI agent:
```python
from app.agents import MyAgent
AGENT_REGISTRY["my-agent"] = MyAgent
```

## 7. MCP Process Client (`app/providers/mcp/client.py`)

Handles launching and interacting with the Chrome DevTools MCP binary:
- `connect()`: spawn process, establish stdio session.
- `list_tools()`: fetch available tools.
- `call_tool(name, arguments)`: run a tool and return concatenated text output.
- `disconnect()`: cleanup.

Customize the launch by setting the appropriate fields in `[mcp]` (e.g., `browser_url`, `headless`, `chrome_args`).

## 8. Tool Schema Conversion (`app/providers/mcp/schema_utils.py`)

`build_args_model(tool_name, schema)` converts MCP JSON schemas to Pydantic models so LangChain can validate tool inputs. When adding your own tool provider, reuse or fork this helper to ensure consistent validation.

## 9. Logging & Debugging

- Planner prints each `ACTION` and result (`[Planner] ACTION -> ...`).
- Worker prints per-iteration tool outcomes (`[ToolAgent] Iteration ...`).
- Failures from MCP tool invocation propagate back as strings, enabling planner replanning.

## 10. Best Practices for Extensions

1. **Configuration-Driven**: Add new fields to `AppSettings` and document them in `config_template.toml`.
2. **Schema Validation**: Always validate tool arguments against schemas before invoking to avoid runtime errors.
3. **Graceful Degradation**: When a tool provider fails setup, surface `setup_error` to the planner so it can respond appropriately.
4. **Logging**: Print concise action/result pairs for observability; avoid leaking secrets.
5. **Testing**: Once CI/tests are available, add targeted tests under `tests/` mirroring the module structure.

With these extension points you can:
- Add new MCP tools (update `config/mcp.json` or launch options).
- Build domain-specific agents (financial dashboards, internal tools).
- Integrate alternative providers (REST APIs, database access) by implementing `BaseToolProvider`.

For any questions, refer to inline docstrings or the existing MCP agent as a template. Happy extending!

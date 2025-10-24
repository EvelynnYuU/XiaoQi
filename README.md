# Agent LangChain

The `app` package is a modular LangChain workflow that fronts one or more MCP (Model Context Protocol) servers. The codebase is organized into small, reusable packages so new agents, providers, or configuration backends can be added without touching the core logic.

## Package Layout

- `app/config_loader/` – Pydantic models and TOML/JSON loaders. Handles LLM and MCP configuration (including optional `config/mcp.json`).
- `app/llm/` – Factories for chat models; currently wraps `ChatOpenAI` with env-variable overrides.
- `app/core_agent/` – Framework-agnostic LangChain loops (`LangChainToolAgent` for single-role automation, `MultiRoleReActAgent` retained for future multi-role scenarios) plus the shared `BaseToolProvider` interface.
- `app/providers/mcp/` – MCP-specific tooling: stdio client, schema→Pydantic conversion, and a provider that exposes remote tools as LangChain `BaseTool`s.
- `app/agents/` – Concrete agent implementations: `LangChainMCPAgent` wires config, LLM, and the MCP provider into `LangChainToolAgent`; `PlannerOverseerAgent` keeps an iterative planner loop that directs the MCP agent command-by-command.
- `app/cli/` – Command-line entry points (`app`) with an agent registry (`--agent` flag) ready for expansion.
- `config/` – Default config files (`config.toml`, `mcp.json`).

## Quick Start

1. Install dependencies:
   ```bash
   uv sync  # or pip install -e .
   ```
2. Configure the LLM and MCP target:
   - Set `llm.api_key`, `llm.base_url`, `llm.model` in `config/config.toml`, or rely on env vars `OPENAI_API_KEY`, `OPENAI_BASE_URL`, `OPENAI_MODEL`.
   - Adjust `mcp.command`/`mcp.args`, or edit `config/mcp.json` for multiple MCP servers (defaults to `chrome-devtools-mcp`).
   - Configure Chrome DevTools MCP options via `mcp.*` fields (e.g. `browser_url`, `ws_endpoint`, `ws_headers`, `executable_path`, `viewport`, `proxy_server`, `chrome_args`, category toggles, etc.). `headless` defaults to `false` to launch a visible browser.
   - Tuning agent behaviour: use `agent.temperature` to adjust LLM creativity, `agent.max_tool_iterations` for worker retry loops, and `agent.planner_max_steps` / `agent.planner_action_delay` to control orchestration cadence.
3. Run the agent (defaults to the planner-over-worker automation):
   ```bash
   uv run app
   ```
   Override the agent or config file at runtime:
   ```bash
   uv run app --agent planner --config /path/to/config.toml
   ```
   Use the single-pass MCP worker:
   ```bash
   uv run app --agent mcp
   ```
   快速调试/故障隔离：planner 流程（LLM 决策、多次 ACTION）出错时，可以用 uv run
    app --agent mcp 直接驱动基础 MCP agent，验证工具链本身是否可用。
  单步手工控制：在不需要规划的场景（仅执行一次操作）时更方便；Planner 的约束会强
    制 JSON 指令和延迟，反而拖慢。
  回退通道：未来扩展或出现网络问题（如 planner 生成格式错误）时，保留最小可行代
    理有助于快速切换/发布 hotfix。
   Use the planner-over-worker agent (planner issues sequential commands to the MCP worker):
   ```bash
   uv run app --agent planner
   ```
   Planner actions follow `ACTION: <tool_name> | <json_args> | <reason>` so the orchestrator can invoke MCP tools directly.

## Extending to Multiple Agents

1. **New Tool Provider** – Implement `BaseToolProvider` (reuse `providers/mcp` as reference). Expose domain-specific tools or aggregate several MCP servers.
2. **New Agent** – Create a module under `agents/` that instantiates `LangChainToolAgent` (and layer in multi-role behaviour via `MultiRoleReActAgent` only if you need it later) with the provider + desired system prompt.
3. **Register for CLI** – Add the new agent class to `cli/main.py::AGENT_REGISTRY` so it can be launched via `--agent my-agent`.
4. **Custom Config** – Extend `config_loader` models or provide your own loader; `LangChainToolAgent` only needs an LLM instance + provider.

This separation lets you drop the packages into a larger multi-agent orchestrator while sharing MCP clients, LLM factories, and configuration logic across agents.

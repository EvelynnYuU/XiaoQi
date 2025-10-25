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
   - 'IMPORTANT' Set `llm.api_key`, `llm.base_url`, `llm.model` in `config/config.toml`, 
   - or rely on env vars `OPENAI_API_KEY`, `OPENAI_BASE_URL`, `OPENAI_MODEL`.
   - Adjust `mcp.command`/`mcp.args`, or edit `config/mcp.json` for multiple MCP servers (defaults to `chrome-devtools-mcp`).
   - Configure Chrome DevTools MCP options via `mcp.*` fields (e.g. `browser_url`, `ws_endpoint`, `ws_headers`, `executable_path`, `viewport`, `proxy_server`, `chrome_args`, category toggles, etc.). `headless` defaults to `false` to launch a visible browser.
   - Use `agent.system_prompt` to fine-tune the MCP worker (e.g., enforce `take_snapshot` before `fill`/`click`). Use `agent.local_system_prompt` to constrain the local `file_ops` agent separately. The planner prompt can remain on defaults; targeted instructions are injected through worker prompts and per-tool hints in the catalog.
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


## Connecting to a running Chrome instance(use your existing Chrome profile )

You can connect to a running Chrome instance by using the --browser-url option. This is useful if you want to use your existing Chrome profile or if you are running the MCP server in a sandboxed environment that does not allow starting a new Chrome instance.

Step 1: Configure the MCP client

Add the --browser-url option to your MCP client configuration. The value of this option should be the URL of the running Chrome instance. http://127.0.0.1:9222 is a common default.
```bash

{
  "mcpServers": {
    "chrome-devtools": {
      "command": "npx",
      "args": [
        "chrome-devtools-mcp@latest",
        "--browser-url=http://127.0.0.1:9222"
      ]
    }
  }
}

```

Step 2: Start the Chrome browser

macOS
   ```bash

/Applications/Google\ Chrome.app/Contents/MacOS/Google\ Chrome --remote-debugging-port=9222 --user-data-dir=/tmp/chrome-profile-stable
   ```

Linux
   ```bash

/usr/bin/google-chrome --remote-debugging-port=9222 --user-data-dir=/tmp/chrome-profile-stable
   ```
Windows
   ```bash
"C:\Program Files\Google\Chrome\Application\chrome.exe" --remote-debugging-port=9222 --user-data-dir="%TEMP%\chrome-profile-stable"
   ```

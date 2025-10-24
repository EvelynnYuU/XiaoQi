# Repository Guidelines

## Project Structure & Module Organization
Core packages live under `app/`. `core_agent/` contains the framework-agnostic LangChain loops (single-role `LangChainToolAgent`, and a retained `MultiRoleReActAgent` for future multi-role scenarios) and shared interfaces, while `providers/` holds provider-specific integrations such as the MCP tool bridge. Concrete agents (for example `agents/mcp_agent.py`, `agents/planner_overseer_agent.py`) wire providers and prompts together. CLI entry points sit in `cli/` and expose the `app` command. Configuration defaults are tracked in `config/`, and additional loaders reside in `config_loader/`. Place reusable utilities alongside their closest domain package; reserve new top-level packages for broadly shared components. Planner actions must follow `ACTION: <tool_name> | <json_args> | <reason>` so the orchestrator can invoke MCP tools directly, and Chrome DevTools MCP options can be tuned via the `mcp.*` settings (e.g. `browser_url`, `ws_endpoint`, `chrome_args`).

## Build, Test, and Development Commands
- `uv sync`: install or update project dependencies defined in `pyproject.toml` and `uv.lock`.
- `uv run app --agent mcp`: launch the default MCP-backed agent using the active config files.
- `uv run python -m app.cli.main --help`: inspect available CLI flags when adding or debugging agents.
- `uv run pytest`: execute unit tests once they are present (expected under `tests/`).
Use `uv run <command>` so the managed environment provides the correct interpreter and dependencies.

## Coding Style & Naming Conventions
Follow PEP 8 with 4-space indentation and descriptive, lower_snake_case function and variable names. Keep classes in CapWords. Type hints are required for public APIs, and Pydantic models should include field descriptions when the schema is exposed to agents. Align import order as stdlib → third-party → local within each module. Run `uv run python -m compileall app` before large refactors to catch syntax regressions if formatters are unavailable. When introducing multi-agent prompts, prefer configuring `agent.planner_prompt`, `agent.executor_prompt`, `agent.planner_max_steps`, `agent.planner_action_delay`, `agent.temperature`, and `agent.max_tool_iterations` rather than hard-coding values.

## Testing Guidelines
Create tests alongside features in `tests/`, mirroring the module path (e.g., `tests/providers/test_mcp_provider.py`). Prefer pytest parametrization for tool scenarios and assert serialized tool schemas when touching provider code. Aim for high coverage on control flow inside `LangChainToolAgent` and any new tool providers. Run `uv run pytest -k <module>` for focused debugging, and include regression tests for reported issues.

## Commit & Pull Request Guidelines
Commits should be concise, present-tense summaries (e.g., `Add MCP provider retry backoff`). Reference related issues with `Refs #123` when applicable. For pull requests, provide: motivation, high-level changes per package, testing evidence (`uv run pytest` output or manual steps), and configuration impacts. Attach agent transcripts or sample commands when behavior changes, and request review from maintainers owning the touched package.

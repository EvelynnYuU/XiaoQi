# Repository Guidelines

## Project Structure & Module Organization
- All production code lives under `app/`. Core loops and shared interfaces are in `app/core_agent/`, provider integrations in `app/providers/`, and concrete agent wiring in `app/agents/`.
- CLI entry points sit in `app/cli/`; they expose the `uv run app --agent <name>` commands.
- Configuration defaults reside in `config/`, with dynamic loading handled by `app/config_loader/`. Keep reusable utilities close to their functional package rather than adding new top-level folders.
- Place tests in `tests/`, mirroring the module path (`tests/providers/test_mcp_provider.py`, etc.). Assets or fixtures should live beside the tests that consume them.

## Build, Test, and Development Commands
- `uv sync` – install or update dependencies defined in `pyproject.toml` and `uv.lock`.
- `uv run app --agent mcp` – start the default MCP-backed agent with the active configuration.
- `uv run python -m app.cli.main --help` – list supported CLI options when troubleshooting new agents.
- `uv run pytest [-k pattern]` – execute the pytest suite; use `-k` for focused runs during debugging.

## Coding Style & Naming Conventions
- Follow PEP 8 with 4-space indentation and descriptive `lower_snake_case` names for functions and variables; classes use `CapWords`.
- Type hints are required for public APIs. When adding Pydantic models, include field descriptions if the schema is exposed to agents.
- Order imports as stdlib → third-party → local. Prefer ASCII in source files unless existing content dictates otherwise.
- Before large refactors, run `uv run python -m compileall app` to catch syntax regressions when formatter hooks are unavailable.

## Testing Guidelines
- Use pytest for all automated tests. New functionality should ship with coverage of success cases, failure branches, and tool schema validation.
- Name tests after the module they target (e.g., `test_langchain_tool_agent_iter_limit`).
- Prefer parametrized tests for tool-provider scenarios and ensure serialized schemas are asserted when touching MCP providers.

## Commit & Pull Request Guidelines
- Craft commits as concise, present-tense summaries (e.g., `Add MCP provider retry backoff`) and group related changes logically.
- Reference issues with `Refs #123` when applicable. Avoid mixing unrelated feature work and cleanups in the same commit.
- Pull requests should outline motivation, summarize changes per package, and include evidence of testing (`uv run pytest` output or manual verification steps). Attach agent transcripts or sample CLI commands whenever behavior changes.

## Agent-Specific Tips
- Planner actions must follow `ACTION: <tool_name> | <json_args> | <reason>` so the orchestrator can invoke MCP tools directly.
- Tune Chrome DevTools MCP behavior through `mcp.*` settings (e.g., `browser_url`, `ws_endpoint`, `chrome_args`) instead of hard-coding values inside agents.
- When introducing new agents, register them in `app/agents/__init__.py` and expose them via `app/cli/main.py` to keep the CLI consistent.

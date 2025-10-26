# Agent LangChain

The `app` package is a modular LangChain workflow that fronts one or more MCP (Model Context Protocol) servers. The codebase is organized into small, reusable packages so new agents, providers, or configuration backends can be added without touching the core logic.

## Demo Videos


- [Autoplay_music.mov](demo_video/2025-10-26 14-41-20.mov) – Usecase 1
- [Search_for_weather_write_to_file_.mov](demo_video/2025-10-26 14-47-55.mov) – Usecase 2


## Quick Start

1. Install dependencies:
   ```bash
   uv sync  # or pip install -e .
   ```

2. Configure the LLM and TIPS: 
   - 'IMPORTANT' Set `llm.api_key`, `llm.base_url`, `llm.model` in `config/config.toml`, 
   - Or rely on env vars `OPENAI_API_KEY`, `OPENAI_BASE_URL`, `OPENAI_MODEL`.
   - We recommend using DeepSeek-V3 as llm.model.
   - We default to using Apple Music to achieve autoplaying music.
   - We do not guarantee that the operations demonstrated in the demo can be replicated when using other models or other music streaming platforms.

3. Run the project

   Run the agent via terminal:
      ```bash
      uv run app
      ```


   or (recommend)


   Launch the web console:
      ```bash
      uv run python -m uvicorn app.api.server:app --reload --port 8000
      ```
   - Visit `http://127.0.0.1:8000/`.

   - This serves the same static assets (including ASR/TTS controls) when you only need the front-end; pair it with the FastAPI backend if you still want streaming logs.
   - Install Flask once via `uv add flask` or `pip install flask` before running the snippet.

## Connecting to a running Chrome instance to use your existing Chrome profile

You can connect to a running Chrome instance by using the --browser-url option. This is useful if you want to use your existing Chrome profile to enjoy perfect AI workflow.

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

## Package Layout

- `app/config_loader/` – Pydantic models and TOML/JSON loaders; looks for `config/config.toml` plus optional `config/mcp.json`.
- `app/llm/` – Chat model factories; wraps `ChatOpenAI` while allowing env overrides and temperature tweaks.
- `app/core_agent/` – Framework-agnostic loops (`LangChainToolAgent`, `MultiRoleReActAgent`) and the shared `BaseToolProvider` contract.
- `app/providers/mcp/` – Chrome DevTools MCP client, schema→Pydantic conversion helpers, and LangChain tool adapters.
- `app/providers/local/` – Minimal local tool provider used in tests and future offline automation.
- `app/agents/` – Production-ready agents: the MCP worker and the planner-over-worker orchestrator.
- `app/api/` – FastAPI app (`app.api.server`) that exposes `/api/chat`, `/api/stream/{session}`, `/api/session/{session}` plus serves static assets.
- `app/cli/` – Command-line entry points (`uv run app`) with the agent registry wired to `planner`, `mcp`, etc.
- `web/` – Static frontend (HTML/CSS/JS) with chat/log panels, pause controls, and browser-based ASR/TTS for demos.
- `demo_video/` – Recorded `.mov` walkthroughs referenced in this README for quick previews.
- `config/` – Default config templates (`config_template.toml`, `mcp.json`).



## Web Console Highlights

- Static UI lives in `web/` and focuses on a two-panel experience (chat history plus live logs) with pause & clear buttons for demos.
<<<<<<< HEAD
- `web/assets/app.js` implements ASR via the browser Web Speech API (语音按钮 → `SpeechRecognition`) and TTS via `SpeechSynthesisUtterance` so every agent reply can be spoken aloud.
- SSE-driven logging means tool traces appear instantly in the log panel while the chat transcript stays clean for user/agent exchanges.
- The voice workflow falls back gracefully when a browser lacks speech APIs—buttons disable themselves and text input remains available.



- `web/assets/app.js` implements ASR via the browser Web Speech API (voice button → `SpeechRecognition`) and TTS via `SpeechSynthesisUtterance` so every agent reply can be spoken aloud.
- SSE-driven logging means tool traces appear instantly in the log panel while the chat transcript stays clean for user/agent exchanges.
- The voice workflow falls back gracefully when a browser lacks speech APIs—buttons disable themselves and text input remains available.

## Product Strategy

### 1. Functional Scope & Priorities
- The product needs (H) an agentic planner/worker loop that can orchestrate MCP tools end-to-end, (H) resilient Chrome automation with session reuse, (M) a voice-friendly web console that streams logs via SSE, (M) config-driven LLM/provider abstraction, and (L) observability hooks (structured logs/metrics). This sprint we will harden the first three by adding planner guardrails, improving Chrome reconnection UX, and polishing the ASR/TTS controls to hit demo quality.

### 2. Implementation Challenges & Mitigations
- Key risks include MCP tool schema drift, brittle browser automation, LLM hallucinations, and streaming UX hiccups. We mitigate them by generating Pydantic models from schemas at runtime (already in `app/providers/mcp/schema_utils.py`), retrying MCP connections with exponential backoff, constraining prompts with task normalization plus temperature caps, and decoupling chat/log SSE channels so UI hiccups do not block tool execution.

### 3. LLM Model Choice
- We adopt DeepSeek-V3 (OpenAI-compatible API) because it balances tool-use accuracy, 32k-context support, and cost—crucial for MCP-heavy automation. We compared Claude 4.5 Sonnet, DeepSeek-R1 (strong reasoning but higher cost), Claude 3.5 Sonnet (excellent language grounding but limited self-host options), and Qwen2.5-72B (fast but weaker tool calling). DeepSeek-V3 consistently returned structured `ACTION` outputs with minimal prompt tuning and offers on-prem deployment paths that align with privacy goals.

### 4. Future Roadmap
- Upcoming work targets (1) a task-template library so planners can reuse best-practice workflows, (2) an evaluation harness with synthetic tasks and regression suites, (3) multi-agent delegation (Planner → Specialist agents) to cover richer domains, and (4) enterprise controls such as per-tenant secrets and audit trails. These unlock repeatability, measurable quality, coverage breadth, and compliance trust—key for scaling beyond demos.

## Architecture Overview

```
┌─────────────┐      ┌─────────────────┐      ┌────────────────────┐
│ Web Console │────▶│ FastAPI / SSE    │────▶│ Planner / Worker    │
│ (web/assets)│◀────│ app.api.server   │◀────│ (app/agents, core)  │
└─────────────┘      └─────────────────┘      │  │                 │
        ▲                  │                  │  ├─LangChainToolAgent
        │                  ▼                  │  └─PlannerOverseerAgent
        │        ┌─────────────────┐          │
        │        │ Config Loader   │          ▼
        │        │ (app/config_*)  │    ┌────────────┐
        │        └─────────────────┘    │ MCP Client │
        │                  │            │ + Providers│
        ▼                  ▼            └────────────┘
   Speech/TTS       LLM Factory (app/llm)       │
   Browser APIs     OpenAI-compatible adapter   ▼
                                             Chrome DevTools
```

- The experience layer (`web/`) captures multimodal input and streams logs via SSE to the FastAPI gateway (`app/api/server.py`). The orchestration layer houses the Planner Overseer (task decomposition, action loop) and LangChainToolAgent worker (tool execution with retries). The tooling layer binds MCP providers, schema-to-Pydantic conversion, and Chrome DevTools sessions. Configuration and LLM factories sit cross-cutting so deployments can swap models or toolchains without touching agent logic.


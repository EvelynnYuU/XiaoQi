# Agent LangChain

The `app` package is a modular LangChain workflow that fronts one or more MCP (Model Context Protocol) servers. The codebase is organized into small, reusable packages so new agents, providers, or configuration backends can be added without touching the core logic.

## Demo Videos

- [Autoplay_music.mov](demo_video/Screen%20Recording%202025-10-26%20at%2003.25.00.mov) – Usecase 1
- [Search_for_weather_write_to_file_.mov](demo_video/Screen%20Recording%202025-10-26%20at%2003.27.18.mov) – Usecase 2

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

   or 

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
- `web/assets/app.js` implements ASR via the browser Web Speech API (语音按钮 → `SpeechRecognition`) and TTS via `SpeechSynthesisUtterance` so every agent reply can be spoken aloud.
- SSE-driven logging means tool traces appear instantly in the log panel while the chat transcript stays clean for user/agent exchanges.
- The voice workflow falls back gracefully when a browser lacks speech APIs—buttons disable themselves and text input remains available.



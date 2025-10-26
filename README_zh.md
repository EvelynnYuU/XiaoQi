# Agent LangChain

`app` 包是一套模块化的 LangChain 工作流，可对接一个或多个 MCP（Model Context Protocol）服务器。代码基于可复用的小型包构建，便于在不触碰核心逻辑的情况下添加新代理、Provider 或配置后端。

## 演示视频

- [Autoplay_music.mov](demo_video/2025-10-26 14-41-20.mov) – 用例 1
- [Search_for_weather_write_to_file_.mov](demo_video/2025-10-26 14-47-55.mov) – 用例 2

## 快速上手

1. 安装依赖：
   ```bash
   uv sync  # 或 pip install -e .
   ```

2. 配置 LLM 与 TIPS：
   - **重要**：在 `config/config.toml` 中设置 `llm.api_key`、`llm.base_url`、`llm.model`。
   - 或者依赖环境变量 `OPENAI_API_KEY`、`OPENAI_BASE_URL`、`OPENAI_MODEL`。
   - 推荐将 `llm.model` 设为 DeepSeek-V3。
   - 默认使用 Apple Music 完成自动播放示例。
   - 如果使用其他模型或音乐平台，无法保证能够复现演示中的操作。

3. 运行项目：

   通过终端运行 Agent：
      ```bash
      uv run app
      ```

   或（推荐）启动 Web 控制台：
      ```bash
      uv run python -m uvicorn app.api.server:app --reload --port 8000
      ```
   - 访问 `http://127.0.0.1:8000/`。
   - 当前命令会在仅需前端时提供相同的静态资源（含 ASR/TTS 控件）；如需流式日志请配合 FastAPI 后端。
   - 运行示例前请先使用 `uv add flask` 或 `pip install flask` 安装一次 Flask。

## 连接到现有 Chrome 实例

可通过 `--browser-url` 选项连接正在运行的 Chrome，从而使用已有的 Chrome Profile，体验更加顺畅。

步骤 1：配置 MCP 客户端

在 MCP 客户端配置中加入 `--browser-url`，其值应为正在运行的 Chrome 实例地址（常见为 `http://127.0.0.1:9222`）。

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

步骤 2：启动 Chrome 浏览器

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

## 目录结构

- `app/config_loader/` – Pydantic 模型与 TOML/JSON Loader，自动查找 `config/config.toml` 和可选的 `config/mcp.json`。
- `app/llm/` – Chat 模型工厂，封装 `ChatOpenAI` 并允许覆盖环境变量与温度。
- `app/core_agent/` – 框架无关的循环（`LangChainToolAgent`、`MultiRoleReActAgent`）及共享的 `BaseToolProvider` 接口。
- `app/providers/mcp/` – Chrome DevTools MCP 客户端、Schema→Pydantic 转换辅助以及 LangChain 工具适配层。
- `app/providers/local/` – 最小型本地工具 Provider，用于测试与未来离线自动化。
- `app/agents/` – 生产可用的 Agent：MCP Worker 与 Planner-over-Worker 编排器。
- `app/api/` – FastAPI 应用（`app.api.server`），提供 `/api/chat`、`/api/stream/{session}`、`/api/session/{session}` 并托管静态资源。
- `app/cli/` – 命令行入口（`uv run app`），可在注册表中选择 `planner`、`mcp` 等 Agent。
- `web/` – 静态前端（HTML/CSS/JS），包含聊天/日志双面板、暂停与清空按钮以及基于浏览器的 ASR/TTS。
- `demo_video/` – README 中引用的 `.mov` 演示录屏。
- `config/` – 默认配置模板（`config_template.toml`、`mcp.json`）。

## Web 控制台亮点

- 静态 UI 位于 `web/`，提供聊天历史+实时日志的双面板体验，并内置暂停/清除按钮便于演示。
- `web/assets/app.js` 通过浏览器 Web Speech API（语音按钮 → `SpeechRecognition`）实现 ASR，并用 `SpeechSynthesisUtterance` 播报 Agent 回复。
- SSE 日志让工具调用轨迹即时显示在日志面板，同时保持聊天记录清爽。
- 当浏览器缺乏语音接口时，语音相关按钮会自动禁用，文本输入仍可正常使用。

## 产品策略

### 1. 功能范围与优先级
- 产品需要（高优先级）可端到端编排 MCP 工具的 Planner/Worker 循环、（高优先级）可复用会话的稳健 Chrome 自动化、（中优先级）支持语音且可通过 SSE 推送日志的 Web 控制台、（中优先级）配置驱动的 LLM/Provider 抽象、（低优先级）结构化日志/指标等可观测性能力。本次迭代聚焦前三项：新增 Planner 保护栏、改善 Chrome 断连自动恢复体验、打磨 ASR/TTS 控件以满足演示质量。

### 2. 实现挑战与应对
- 主要风险包括 MCP 工具 Schema 演化、浏览器自动化脆弱、LLM 幻觉以及流式交互抖动。应对方式：在运行时基于 Schema 生成 Pydantic 模型（`app/providers/mcp/schema_utils.py` 已实现）、对 MCP 连接使用指数退避重试、通过目标归一化与温度上限限制提示词、将聊天与日志的 SSE 通道解耦，避免前端卡顿阻塞工具执行。

### 3. LLM 模型选择
- 选用 DeepSeek-V3（兼容 OpenAI API），因为其工具调用准确率、32k 上下文与成本之间取得平衡，适合 MCP 密集型自动化。对比选项包括 Claude 4.5 Sonnet, DeepSeek-R1（推理强但费用高）,Claude 3.5 Sonne 语言基础扎实，但自主托管选项有限）, Qwen2.5-72B（速度快但工具调用较脆）。DeepSeek-V3 在 `ACTION` 结构化输出上几乎无需调参且支持本地化部署，满足隐私与合规需求。

### 4. 未来路线
- 规划中的能力包括：（1）任务模板库，便于 Planner 复用最佳实践工作流；（2）包含合成任务与回归集的评测框架；（3）多智能体委派（Planner → 专家 Agent），以覆盖更丰富的领域；（4）企业级控制，如租户级密钥与审计追踪。这些能力分别提升复制性、可量化质量、场景覆盖度与合规可信度，是从演示迈向规模化落地的关键。

## 架构概览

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

- 体验层（`web/`）收集多模态输入，并通过 SSE 将日志推送到 FastAPI 网关（`app/api/server.py`）。
- 编排层包含 Planner Overseer（任务拆解与动作循环）与 LangChainToolAgent Worker（执行工具并处理重试）。
- 工具层负责绑定 MCP Provider、将 Schema 转为 Pydantic，并维持 Chrome DevTools 会话。
- 配置加载与 LLM Factory 作为横切层，使得部署可在不改动 Agent 逻辑的情况下替换模型或工具链。

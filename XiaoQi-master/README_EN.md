# 🤖 XiaoQi Agent - Intelligent Voice Interaction Automation System

[中文文档](README_CN.md) | English

XiaoQi Agent is a powerful multi-agent automation system that integrates speech recognition, large language models, and browser automation capabilities.

## ✨ Key Features

- 🎤 **Voice Interaction**: Support voice input via ASR (Automatic Speech Recognition)
- 🧠 **Doubao LLM**: Integrated Doubao 1.6 Thinking Model for powerful understanding
- 🌐 **Browser Automation**: 30+ tools based on Chrome DevTools MCP
- 🚀 **Multi-Agent Modes**: MCP direct, Planner, and Voice interaction modes
- 📚 **Complete Documentation**: Comprehensive Chinese documentation and code comments
- 🔧 **Modular Architecture**: Highly modular design for easy extension and maintenance

## 📦 Project Structure

```
XiaoQi-master/
├── app/                          # Core application code
│   ├── agents/                   # Agent implementations
│   │   ├── voice_agent.py        # Voice interaction agent (core feature)
│   │   ├── mcp_agent.py          # MCP tool agent
│   │   └── planner_overseer_agent.py # Planner agent
│   ├── providers/                # Tool providers
│   │   ├── asr_provider.py       # ASR speech recognition provider
│   │   ├── mcp/                  # MCP tool provider
│   │   └── base.py               # Base tool provider
│   ├── core_agent/               # Core agent logic
│   ├── config_loader/            # Configuration loading system
│   ├── llm/                      # LLM factory
│   └── cli/                      # Command-line interface
├── config/                       # Configuration files
│   ├── config.toml               # Main configuration (with Chinese comments)
│   └── mcp.json                  # MCP server configuration
├── docs/                         # English documentation
├── README_CN.md                  # Complete Chinese guide (this file)
├── README_EN.md                  # English documentation
├── AGENTS.md                     # Agent development guide
├── start_voice_agent.bat         # Windows startup script
└── start_voice_agent.sh          # Linux/Mac startup script
```

## 🚀 Quick Start

### 1. Install Dependencies

```bash
pip install langchain langchain-openai langgraph mcp pydantic python-dotenv toml requests
```

### 2. Configure API Keys

Edit `config/config.toml`:

```toml
[llm]
model = "doubao-seed-1.6-thinking"
base_url = "https://openai.qiniu.com/v1"
api_key = "sk-your-api-key-here"     # Replace with your API key

[agent]
planner_max_steps = 6
max_tool_iterations = 5

[mcp]
command = "npx"
args = ["-y", "chrome-devtools-mcp@latest"]
headless = false    # false = show browser window
```

### 3. Start Agent

```bash
# Voice interaction mode (Recommended)
python -m app.cli.main --agent voice

# Planner mode (Complex tasks)
python -m app.cli.main --agent planner

# MCP direct mode (Quick operations)
python -m app.cli.main --agent mcp
```

### 4. Voice Interaction

#### Start Voice Agent

```bash
python -m app.cli.main --agent voice
```

#### Record Audio

**Windows**: `Win+R` → type `soundrecorder`
**Mac**: Use Voice Memos app
**Linux**: `arecord -d 5 -f cd -t wav command.wav`

**Supported Formats**: MP3, WAV, M4A, FLAC

#### Using Voice Input

```
You (text or 'voice:filename.mp3')> voice:command.wav
🎤 Transcription: Open Baidu homepage
Agent> I've opened Baidu homepage for you.

You (text or 'voice:filename.mp3')> Search for Python tutorials
Agent> Searched for Python tutorials.
```

### 5. Agent Modes

#### 1. Voice Agent (`--agent voice`)
- **Features**: Voice and text mixed input
- **Use Case**: Voice control, demonstrations
- **Tools**: ASR + MCP + LLM

#### 2. Planner Agent (`--agent planner`) [Default]
- **Features**: Auto decompose complex tasks
- **Use Case**: Complex automation tasks
- **Tools**: MCP + LLM planning

#### 3. MCP Agent (`--agent mcp`)
- **Features**: Direct tool calling, fast response
- **Use Case**: Simple single operations
- **Tools**: Direct MCP tool calls

## 🛠️ Available Tools

### Browser Operations (30+ tools)

- `navigate_page` - Navigate to URL
- `click` - Click element
- `fill` - Fill form field
- `take_screenshot` - Take screenshot
- `take_snapshot` - Get page structure
- `evaluate_script` - Execute JavaScript
- `list_console_messages` - Get console messages
- `list_network_requests` - Get network requests
- `performance_start_trace` - Performance analysis
- And more...

### ASR Tools
- `speech_to_text` - Convert speech to text (auto-called)

## 💡 Use Cases

### Case 1: Voice Control Browser

```
You> voice:search.wav
🎤 Transcription: "Open Baidu and search for Python tutorials"
→ Open Baidu → Enter keywords → Click search → Return results
```

### Case 2: Complex Task Automation

```
You> Search today's AI news, summarize top 3, and take screenshot
→ Agent plans 6 steps → Execute step by step → Return summary
```

### Case 3: Quick Operations

```
You> Open https://example.com
→ Directly call navigate_page tool → Done
```

## 🔒 Security

- ⚠️ Never commit real API keys to Git
- ✅ Use environment variables for sensitive data
- ✅ Rotate API keys regularly
- ✅ Add `config/config.toml` to `.gitignore`

## 📚 Development

### Code Style
- Follow PEP 8
- Use type hints
- Add detailed comments
- Write tests

### Testing
```bash
uv run pytest
python -m compileall app
```

## 🎊 Project Highlights

1. **Ready to Use**: Pre-configured with Doubao LLM and ASR
2. **Chinese-First**: Complete Chinese documentation and code comments
3. **Voice Innovation**: Complete voice interaction agent
4. **Modular**: Easy to extend and maintain
5. **Production-Ready**: Comprehensive error handling

## 📞 Support

- 📖 Chinese Documentation: `README_CN.md`
- 📖 English Documentation: This file
- 💬 Submit Issues
- 📧 Check code comments for implementation details

## 📄 License

This project follows the project license terms.

## 🙏 Acknowledgments

- LangChain Team - Agent framework
- Qiniu Cloud - ASR and LLM services
- Chrome DevTools Team - MCP tools
- All contributors and users

---

**🎉 Get Started**: Run `python -m app.cli.main --agent voice`

**Need Help**: Check "Troubleshooting" and "FAQ" sections above

**Current Version**: v0.2.0 | **Last Updated**: 2025-10-25

## 🛠️ Available Tools

### Browser Operations (30+ tools)

- `navigate_page` - Navigate to URL
- `click` - Click element
- `fill` - Fill form field
- `take_screenshot` - Take screenshot
- `take_snapshot` - Get page structure
- `evaluate_script` - Execute JavaScript
- `list_console_messages` - Get console messages
- `list_network_requests` - Get network requests
- `performance_start_trace` - Performance analysis
- And more...

### ASR Tools
- `speech_to_text` - Convert speech to text (auto-called)

## 💡 Use Cases

### Case 1: Voice Control Browser

```
You> voice:search.wav
🎤 Transcription: "Open Baidu and search for Python tutorials"
→ Open Baidu → Enter keywords → Click search → Return results
```

### Case 2: Complex Task Automation

```
You> Search today's AI news, summarize top 3, and take screenshot
→ Agent plans 6 steps → Execute step by step → Return summary
```

### Case 3: Quick Operations

```
You> Open https://example.com
→ Directly call navigate_page tool → Done
```

## 🐛 Troubleshooting

**Q: Module not found**
```bash
cd XiaoQi-master/XiaoQi-master
```

**Q: Invalid API key**
Check `api_key` in `config/config.toml`

**Q: Audio recognition failed**
- Check audio format (WAV recommended)
- Ensure clear audio
- Check network connection

**Q: Chrome startup failed**
```toml
[mcp]
headless = true
```

## 📊 API Services

### ASR Service (Speech Recognition)
- **Provider**: Qiniu Cloud
- **Pricing**: 0.08 CNY/minute
- **Endpoint**: https://openai.qiniu.com/v1/voice/asr
- **Formats**: MP3, WAV, M4A, FLAC

### LLM Service (Doubao Model)
- **Model**: doubao-seed-1.6-thinking
- **Endpoint**: https://openai.qiniu.com/v1
- **Alternative**: https://api.qnaigc.com/v1
- **Type**: OpenAI-compatible API

## 🔌 Connect to Running Chrome

### Step 1: Start Chrome with debugging

**Windows**:
```bash
"C:\Program Files\Google\Chrome\Application\chrome.exe" --remote-debugging-port=9222 --user-data-dir="%TEMP%\chrome-profile"
```

**Mac**:
```bash
/Applications/Google\ Chrome.app/Contents/MacOS/Google\ Chrome --remote-debugging-port=9222 --user-data-dir=/tmp/chrome-profile
```

**Linux**:
```bash
google-chrome --remote-debugging-port=9222 --user-data-dir=/tmp/chrome-profile
```

### Step 2: Configure connection

In `config/config.toml`:
```toml
[mcp]
browser_url = "http://127.0.0.1:9222"
```

## 🎯 Extending the System

### Create Custom Agent

```python
from app.core_agent import LangChainToolAgent
from app.llm import create_chat_model

class MyAgent:
    def __init__(self, settings):
        self.llm = create_chat_model(settings.llm)
        self.agent = LangChainToolAgent(
            llm=self.llm,
            system_prompt="Your prompt",
            tool_provider=my_provider
        )
    
    async def arun(self, user_input: str) -> str:
        return await self.agent.arun(user_input)
```

### Register to CLI

In `app/cli/main.py`:
```python
AGENT_REGISTRY = {
    "mcp": LangChainMCPAgent,
    "planner": PlannerOverseerAgent,
    "voice": VoiceInteractionAgent,
    "my-agent": MyAgent,  # Add your agent
}
```

## 📝 Configuration Reference

| Parameter | Default | Range | Description |
|-----------|---------|-------|-------------|
| `planner_max_steps` | 6 | 1-20 | Max planning steps |
| `planner_action_delay` | 1.0 | ≥0.0 | Delay between steps (s) |
| `temperature` | 0.0 | 0.0-2.0 | LLM temperature |
| `max_tool_iterations` | 5 | 1-20 | Max tool calls |
| `headless` | false | - | Headless mode |

## ❓ FAQ

**Q: How to get API keys?**
Visit Qiniu Cloud → Register → Console → API Key Management

**Q: Supported languages?**
- ASR: Chinese (Mandarin)
- LLM: Chinese and English

**Q: Can I use offline?**
ASR and LLM require internet. MCP tools run locally.

**Q: How to improve recognition accuracy?**
- Clear pronunciation
- Quiet environment
- Quality recording device
- Short commands

**Q: Pricing?**
- ASR: 0.08 CNY/minute
- LLM: Token-based pricing

## 🔧 Common Commands

```bash
# View help
python -m app.cli.main --help

# Start voice agent
python -m app.cli.main --agent voice

# Custom configuration
python -m app.cli.main --config my_config.toml

# Test configuration
python -c "from app.config_loader import load_config; print(load_config().llm.model)"
```

## 🎓 Code Documentation

All core code files include detailed Chinese comments:

- `app/agents/voice_agent.py` - Voice agent implementation
- `app/providers/asr_provider.py` - ASR tool provider
- `app/agents/mcp_agent.py` - MCP agent
- `app/cli/main.py` - CLI entry point
- `app/config_loader/` - Configuration loader
- `app/llm/openai.py` - LLM factory

Each class and function includes:
- Detailed docstrings
- Parameter descriptions
- Return value documentation
- Usage examples

## 🏗️ Architecture

```
User Input (Voice/Text)
    ↓
ASR Recognition (if voice)
    ↓
Doubao LLM Understanding
    ↓
MCP Tools Execution
    ↓
Return Results
```

### Core Components

1. **VoiceInteractionAgent**: Voice interaction controller
2. **ASRToolProvider**: Speech-to-text conversion
3. **MCPToolProvider**: Browser automation
4. **LangChainToolAgent**: Core agent logic

## 📈 Performance

| Operation | Response Time | Resource Usage |
|-----------|--------------|----------------|
| ASR Recognition | 1-3s | Low |
| LLM Response | 2-5s | Medium |
| Tool Execution | 0.5-2s | Low-Medium |
| Complete Flow | 3-10s | Medium |

**System Requirements**:
- Python 3.10+
- Memory 2GB+ (4GB recommended)
- Disk 500MB+
- Stable internet connection

## 🚀 Quick Start Scripts

### Windows
Double-click `start_voice_agent.bat` or:
```bash
python -m app.cli.main --agent voice
```

### Linux/Mac
```bash
chmod +x start_voice_agent.sh
./start_voice_agent.sh
```

## 🔒 Security

- ⚠️ Never commit real API keys to Git
- ✅ Use environment variables for sensitive data
- ✅ Rotate API keys regularly
- ✅ Add `config/config.toml` to `.gitignore`

## 📚 Development

### Code Style
- Follow PEP 8
- Use type hints
- Add detailed comments
- Write tests

### Testing
```bash
uv run pytest
python -m compileall app
```

## 🎊 Project Highlights

1. **Ready to Use**: Pre-configured with Doubao LLM and ASR
2. **Chinese-First**: Complete Chinese documentation and code comments
3. **Voice Innovation**: Complete voice interaction agent
4. **Modular**: Easy to extend and maintain
5. **Production-Ready**: Comprehensive error handling

## 📞 Support

- 📖 Chinese Documentation: `README_CN.md`
- 📖 English Documentation: This file
- 💬 Submit Issues
- 📧 Check code comments for implementation details

## 📄 License

This project follows the project license terms.

## 🙏 Acknowledgments

- LangChain Team - Agent framework
- Qiniu Cloud - ASR and LLM services
- Chrome DevTools Team - MCP tools
- All contributors and users

---

**🎉 Get Started**: Run `python -m app.cli.main --agent voice`

**Need Help**: Check "Troubleshooting" and "FAQ" sections above

**Current Version**: v0.2.0 | **Last Updated**: 2025-10-25

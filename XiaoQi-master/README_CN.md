# 🤖 XiaoQi Agent - 智能语音交互自动化系统

XiaoQi Agent是一个强大的多Agent自动化系统，集成了语音识别、大语言模型和浏览器自动化功能。

## ✨ 核心特性

- 🎤 **语音交互**: 支持语音输入，通过ASR自动转换为文本指令
- 🧠 **豆包LLM**: 集成豆包1.6思考模型，提供强大的理解和推理能力
- 🌐 **浏览器自动化**: 基于Chrome DevTools MCP的30+种工具
- 🚀 **多Agent模式**: MCP直接模式、规划器模式、语音交互模式
- 📚 **完整中文文档**: 包含详细的使用说明、配置指南和开发文档
- 🔧 **模块化架构**: 高度模块化设计，易于扩展和维护

## 📦 项目结构

```
XiaoQi-master/
├── app/                          # 核心应用代码
│   ├── agents/                   # Agent实现
│   │   ├── voice_agent.py        # 语音交互Agent（核心功能）
│   │   ├── mcp_agent.py          # MCP工具Agent
│   │   └── planner_overseer_agent.py # 规划器Agent
│   ├── providers/                # 工具提供者
│   │   ├── asr_provider.py       # ASR语音识别提供者
│   │   ├── mcp/                  # MCP工具提供者
│   │   └── base.py               # 基础工具提供者
│   ├── core_agent/               # Agent核心逻辑
│   ├── config_loader/            # 配置加载系统
│   ├── llm/                      # LLM工厂
│   └── cli/                      # 命令行接口
├── config/                       # 配置文件
│   ├── config.toml               # 主配置文件（中文注释）
│   └── mcp.json                  # MCP服务器配置
├── docs/                         # 英文文档
├── README_CN.md                  # 中文完整指南（本文件）
├── README_EN.md                  # 英文文档
├── AGENTS.md                     # Agent开发指南
├── start_voice_agent.bat         # Windows启动脚本
└── start_voice_agent.sh          # Linux/Mac启动脚本
```

## 🚀 快速开始

### 1. 安装依赖

```bash
pip install langchain langchain-openai langgraph mcp pydantic python-dotenv toml requests
```

### 2. 配置API密钥

编辑 `config/config.toml`:

```toml
[llm]
model = "doubao-seed-1.6-thinking"
base_url = "https://openai.qiniu.com/v1"
api_key = "sk-your-api-key-here"     # 替换为您的密钥

[agent]
planner_max_steps = 6
max_tool_iterations = 5

[mcp]
command = "npx"
args = ["-y", "chrome-devtools-mcp@latest"]
headless = false    # false=显示浏览器窗口
```

### 3. 启动Agent

```bash
# 语音交互模式（推荐）
python -m app.cli.main --agent voice

# 规划器模式（复杂任务）
python -m app.cli.main --agent planner

# MCP直接模式（快速操作）
python -m app.cli.main --agent mcp
```

## 🎤 语音交互使用

### 启动语音Agent

```bash
python -m app.cli.main --agent voice
```

### 录制音频

**Windows**: `Win+R` → 输入 `soundrecorder`  
**Mac**: 使用"语音备忘录"应用  
**Linux**: `arecord -d 5 -f cd -t wav command.wav`

**支持格式**: MP3, WAV, M4A, FLAC

### 使用语音输入

```
You (文本或 'voice:文件名.mp3')> voice:command.wav
🎤 语音识别结果: 打开百度首页
Agent> 好的，我已经为您打开了百度首页。

You (文本或 'voice:文件名.mp3')> 搜索Python教程
Agent> 已为您搜索Python教程。
```

### 语音录制技巧

- ✅ 清晰发音，避免背景噪音
- ✅ 使用简短明确的指令（如"打开百度"）
- ✅ 保持录音环境安静
- ✅ 录音时长建议5-10秒

## 🔧 Agent模式说明

### 1. 语音Agent (`--agent voice`)
- **特点**: 支持语音和文本混合输入
- **适用**: 语音控制、演示场景
- **工具**: ASR + MCP + LLM

```bash
python -m app.cli.main --agent voice
You> voice:open_baidu.wav
```

### 2. 规划器Agent (`--agent planner`) [默认]
- **特点**: 自动分解复杂任务为多步骤
- **适用**: 复杂自动化任务
- **工具**: MCP + LLM规划

```bash
python -m app.cli.main --agent planner
You> 搜索今天的AI新闻并总结前3条
```

### 3. MCP Agent (`--agent mcp`)
- **特点**: 直接调用工具，响应快速
- **适用**: 简单单次操作  
- **工具**: MCP工具直接调用

```bash
python -m app.cli.main --agent mcp
You> 打开 https://www.baidu.com
```

## ⚙️ 配置说明

### LLM配置

```toml
[llm]
model = "doubao-seed-1.6-thinking"    # LLM模型名称
base_url = "https://openai.qiniu.com/v1"  # API地址（备用: https://api.qnaigc.com/v1）
api_key = "sk-your-key"               # API密钥
```

**环境变量**（可选）:
```bash
export OPENAI_API_KEY="sk-your-key"
export OPENAI_BASE_URL="https://openai.qiniu.com/v1"
export OPENAI_MODEL="doubao-seed-1.6-thinking"
```

### Agent配置

```toml
[agent]
system_prompt = "你的自定义提示词..."
planner_max_steps = 6          # 规划器最大步数（1-20）
planner_action_delay = 1.0     # 步骤间延迟（秒）
temperature = 0.0              # LLM温度（0.0-2.0）
max_tool_iterations = 5        # 最大工具调用次数（1-20）
```

**参数说明**:
- `planner_max_steps`: 值越大支持更复杂任务，但响应变慢
- `temperature`: 0.0=确定性（推荐自动化），1.0=创造性
- `max_tool_iterations`: 控制单轮最大工具调用，影响成本

### MCP配置

```toml
[mcp]
command = "npx"
args = ["-y", "chrome-devtools-mcp@latest"]
headless = false                # true=无窗口模式
viewport = "1280x720"           # 浏览器窗口大小
# browser_url = "http://127.0.0.1:9222"  # 连接已运行的Chrome
```

## 🛠️ 可用工具

### 浏览器操作（30+工具）

**页面导航**:
- `navigate_page` - 打开网页
- `navigate_page_history` - 前进/后退
- `new_page` - 新建标签页
- `click` - 点击元素
- `fill` - 填写表单
- `take_screenshot` - 截图
- `take_snapshot` - 获取页面结构

**高级功能**:
- `evaluate_script` - 执行JavaScript
- `list_console_messages` - 获取控制台消息
- `list_network_requests` - 查看网络请求
- `performance_start_trace` - 性能分析
- `emulate_network` - 网络模拟
- `emulate_cpu` - CPU限速

### ASR工具
- `speech_to_text` - 语音转文本（自动调用）

## 💡 使用场景

### 场景1: 语音控制浏览器

```
You> voice:search.wav
🎤 识别: "打开百度搜索Python教程"
→ 打开百度 → 输入关键词 → 点击搜索 → 返回结果
```

### 场景2: 复杂任务自动化

```
You> 搜索今天的AI新闻，总结前3条，并截图
→ Agent自动规划6个步骤 → 逐步执行 → 返回总结
```

### 场景3: 快速操作

```
You> 打开 https://example.com
→ 直接调用navigate_page工具 → 完成
```

## 🐛 故障排除

### 常见问题

**Q: 找不到模块**
```bash
# 确保在项目根目录
cd XiaoQi-master/XiaoQi-master
```

**Q: API密钥无效**
```bash
# 检查config/config.toml中的api_key
# 确保密钥格式正确（sk-开头）
```

**Q: 音频识别失败**
- 检查音频格式（推荐WAV）
- 确保音频清晰无杂音
- 检查网络连接

**Q: Chrome启动失败**
```toml
# 尝试无头模式
[mcp]
headless = true
```

**Q: 程序卡住**
- 按 `Ctrl+C` 中断
- 检查网络连接
- 查看错误日志

### 错误代码

- `ModuleNotFoundError` → 运行 `pip install ...` 安装依赖
- `API密钥错误` → 检查 `config/config.toml` 中的 `api_key`
- `音频文件未找到` → 检查文件路径是否正确
- `Chrome连接失败` → 设置 `headless=true` 或检查Chrome安装

## 📊 API服务

### ASR服务（语音识别）
- **提供商**: 七牛云
- **价格**: 0.08元/分钟
- **接口**: https://openai.qiniu.com/v1/voice/asr
- **格式**: MP3, WAV, M4A, FLAC

### LLM服务（豆包大模型）
- **模型**: doubao-seed-1.6-thinking
- **接口**: https://openai.qiniu.com/v1
- **备用**: https://api.qnaigc.com/v1
- **类型**: OpenAI兼容接口

## 🔌 连接已运行的Chrome

### 步骤1: 启动Chrome（调试模式）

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

### 步骤2: 配置连接

在 `config/config.toml` 中:
```toml
[mcp]
browser_url = "http://127.0.0.1:9222"
```

或在 `config/mcp.json` 中:
```json
{
  "mcpServers": {
    "chrome-devtools": {
      "command": "npx",
      "args": [
        "-y",
        "chrome-devtools-mcp@latest",
        "--browser-url=http://127.0.0.1:9222"
      ]
    }
  }
}
```

## 🎯 扩展开发

### 创建自定义Agent

```python
from app.core_agent import LangChainToolAgent, BaseToolProvider
from app.llm import create_chat_model

class MyAgent:
    def __init__(self, settings):
        self.llm = create_chat_model(settings.llm)
        self.agent = LangChainToolAgent(
            llm=self.llm,
            system_prompt="你的提示词",
            tool_provider=my_provider,
            max_tool_iterations=5
        )
    
    async def arun(self, user_input: str) -> str:
        return await self.agent.arun(user_input)
```

### 注册到CLI

在 `app/cli/main.py` 中:
```python
from app.agents.my_agent import MyAgent

AGENT_REGISTRY = {
    "mcp": LangChainMCPAgent,
    "planner": PlannerOverseerAgent,
    "voice": VoiceInteractionAgent,
    "my-agent": MyAgent,  # 新增
}
```

然后运行:
```bash
python -m app.cli.main --agent my-agent
```

## 📝 配置参数速查

| 参数 | 默认值 | 范围 | 说明 |
|------|--------|------|------|
| `planner_max_steps` | 6 | 1-20 | 规划器最大步数 |
| `planner_action_delay` | 1.0 | ≥0.0 | 步骤间延迟（秒）|
| `temperature` | 0.0 | 0.0-2.0 | LLM温度 |
| `max_tool_iterations` | 5 | 1-20 | 最大工具调用 |
| `headless` | false | - | 无头模式 |

## 🎯 最佳实践

### 语音识别优化
- 使用高质量麦克风
- 保持安静环境
- 清晰标准发音
- 简短明确指令

### Agent选择
- **语音Agent**: 语音控制、演示
- **规划器Agent**: 复杂多步骤任务  
- **MCP Agent**: 简单快速操作

### 性能优化
```toml
# 提高速度
planner_max_steps = 4
max_tool_iterations = 3
headless = true

# 降低成本
temperature = 0.0
max_tool_iterations = 3
```

## ❓ 常见问题（FAQ）

**Q1: 如何获取API密钥？**
访问七牛云官网注册账号 → 控制台 → API密钥管理 → 创建密钥

**Q2: 支持哪些语言？**
- ASR: 中文（普通话）
- LLM: 中文和英文

**Q3: 可以离线使用吗？**
ASR和LLM需要网络，MCP工具可本地运行

**Q4: 如何提高识别准确率？**
- 清晰发音
- 安静环境
- 高质量录音设备
- 简短指令

**Q5: 费用如何？**
- ASR: 0.08元/分钟
- LLM: 按token计费

**Q6: 程序卡住怎么办？**
按 `Ctrl+C` 中断 → 检查网络 → 查看日志

## 🔧 常用命令

```bash
# 查看帮助
python -m app.cli.main --help

# 启动语音Agent
python -m app.cli.main --agent voice

# 使用自定义配置
python -m app.cli.main --config my_config.toml

# 测试配置
python -c "from app.config_loader import load_config; print(load_config().llm.model)"
```

## 🎓 代码注释说明

所有核心代码文件都包含详细的中文注释：

- `app/agents/voice_agent.py` - 语音Agent实现
- `app/providers/asr_provider.py` - ASR工具提供者
- `app/agents/mcp_agent.py` - MCP Agent
- `app/cli/main.py` - CLI入口点
- `app/config_loader/` - 配置加载模块
- `app/llm/openai.py` - LLM工厂

每个类和函数都有：
- 详细的文档字符串
- 参数和返回值说明
- 使用示例
- 注意事项

## 🏗️ 技术架构

```
用户输入（语音/文本）
    ↓
ASR识别（如果是语音）
    ↓
豆包LLM理解意图
    ↓
调用MCP工具执行
    ↓
返回结果给用户
```

### 核心组件

1. **VoiceInteractionAgent**: 语音交互控制器
2. **ASRToolProvider**: 语音转文本
3. **MCPToolProvider**: 浏览器自动化
4. **LangChainToolAgent**: Agent核心逻辑

## 📈 性能指标

| 操作 | 响应时间 | 资源占用 |
|------|---------|---------|
| 语音识别 | 1-3秒 | 低 |
| LLM响应 | 2-5秒 | 中 |
| 工具调用 | 0.5-2秒 | 低-中 |
| 完整流程 | 3-10秒 | 中 |

**系统要求**:
- Python 3.10+
- 内存 2GB+（推荐4GB）
- 磁盘 500MB+
- 稳定网络连接

## 🚀 启动脚本

### Windows
双击运行 `start_voice_agent.bat` 或:
```batch
python -m app.cli.main --agent voice
```

### Linux/Mac  
```bash
chmod +x start_voice_agent.sh
./start_voice_agent.sh
```

## 🎯 完整使用示例

### 示例1: 语音搜索

```
$ python -m app.cli.main --agent voice

🎤 语音Agent已就绪！

You> voice:search_python.wav
🎤 语音识别结果: 百度搜索Python教程
[ToolAgent] 调用 navigate_page
[ToolAgent] 调用 fill  
[ToolAgent] 调用 click
Agent> 已为您搜索Python教程，找到相关结果。

You> 给页面截图
[ToolAgent] 调用 take_screenshot
Agent> 已截图保存。

You> exit
👋 再见！
```

### 示例2: 规划器任务

```
$ python -m app.cli.main --agent planner

You> 搜索今天的新闻并总结前3条

[Planner] 制定计划:
STEP 1: 打开新闻网站
STEP 2: 搜索关键词
STEP 3: 提取前3条新闻
STEP 4: 总结内容

Agent> 已完成任务。以下是新闻总结：
1. ...
2. ...
3. ...
```

## 🔒 安全提示

- ⚠️ 不要将包含真实API密钥的配置文件提交到Git
- ✅ 使用环境变量存储敏感信息
- ✅ 定期轮换API密钥
- ✅ 将 `config/config.toml` 添加到 `.gitignore`

## 📚 开发指南

### 代码规范
- 遵循PEP 8
- 使用类型提示
- 添加详细注释
- 编写测试用例

### 测试
```bash
# 运行测试
uv run pytest

# 语法检查  
python -m compileall app
```

### 提交规范
```bash
# 提交格式
Add voice interaction feature
Fix ASR provider error handling  
Update configuration documentation
```

## 🎊 项目特色

1. **开箱即用**: 预配置豆包LLM和ASR服务
2. **中文优先**: 完整中文文档和代码注释
3. **语音创新**: 完整的语音交互Agent
4. **模块化**: 易于扩展和维护
5. **生产就绪**: 完善的错误处理

## 📞 获取帮助

- 📖 查看本文档（README_CN.md）
- 📖 查看英文文档（README.md）
- 💬 提交Issue报告问题
- 📧 查看代码注释了解实现

## 📄 许可证

本项目遵循项目许可证条款。

## 🙏 致谢

- LangChain团队 - Agent框架
- 七牛云 - ASR和LLM服务
- Chrome DevTools团队 - MCP工具
- 所有贡献者和用户

---

**🎉 开始使用**: 运行 `python -m app.cli.main --agent voice`

**需要帮助**: 查看上方"故障排除"和"常见问题"部分

**当前版本**: v0.2.0 | **更新日期**: 2025-10-25

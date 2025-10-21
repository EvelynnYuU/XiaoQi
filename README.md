# Simple Agent

简化版AI Agent工作流框架，基于OpenManus系统分析，保留了核心概念但大大简化了实现复杂度。

## 特性

- **模块化设计**: 清晰的模块分离，便于扩展
- **工具系统**: 可插拔的工具架构
- **内存管理**: 对话历史跟踪
- **异步支持**: 全异步实现，支持并发操作
- **错误处理**: 完善的异常处理机制
- **配置管理**: 支持TOML配置文件和环境变量
- **提示词隔离**: 独立的提示词管理系统

## 快速开始

### 1. 安装依赖

使用uv包管理器（推荐）：

```bash
# 安装uv
pip install uv

# 安装项目依赖
uv sync
```

或使用传统方式：

```bash
pip install -e .
```

### 2. 配置设置

#### 方式一：使用TOML配置文件（推荐）

编辑 `config.toml` 文件：

```toml
[llm]
model = "gpt-3.5-turbo"
api_key = "your-api-key-here"  # 或从环境变量获取
base_url = "https://api.openai.com/v1"

[agent]
name = "SimpleAgent"
max_steps = 10
system_prompt_type = "basic_agent"
```

#### 方式二：使用环境变量

```bash
export OPENAI_API_KEY="your-api-key-here"
export OPENAI_MODEL="gpt-3.5-turbo"
export AGENT_NAME="MyAgent"
export AGENT_MAX_STEPS="20"
```

### 3. 运行程序

```bash
# 交互模式
python run.py

# 演示模式
python run.py demo

# 运行示例
python run.py example

# 测试功能
python run.py test
```

## 配置管理

### 直接编辑配置文件

所有配置都通过 `config.toml` 文件进行管理：

```toml
[llm]
model = "gpt-3.5-turbo"
api_key = "your-api-key-here"
temperature = 0.7

[agent]
name = "SimpleAgent"
max_steps = 10
system_prompt_type = "basic_agent"

[prompts.system]
basic_agent = "你是一个有用的AI助手..."
```

### 环境变量覆盖

环境变量会覆盖配置文件中的设置：

```bash
export OPENAI_API_KEY="your-key"
export OPENAI_MODEL="gpt-4"
export AGENT_NAME="MyAgent"
```

## 项目结构

```
simple_agent/
├── main.py                    # 主程序入口
├── run.py                     # 快速启动脚本
├── example.py                 # 使用示例
├── config.toml               # TOML配置文件
├── pyproject.toml            # 项目配置和依赖
├── uv.lock                   # 依赖锁定文件
├── agent/                    # Agent模块
│   ├── base.py              # Agent基类
│   └── simple_agent.py      # 简化版Agent实现
├── tools/                    # 工具模块
│   ├── base.py              # 工具基类
│   ├── calculator.py        # 计算器工具
│   ├── file_ops.py          # 文件操作工具
│   └── terminate.py         # 终止工具
├── llm/                      # LLM模块
│   └── client.py            # LLM客户端
├── schema/                   # 数据模型
│   └── models.py            # 核心数据模型
├── prompts/                  # 提示词模块
│   ├── base.py              # 提示词基类
│   ├── system_prompts.py    # 系统提示词
│   └── agent_prompts.py     # Agent提示词
├── configs/                  # 配置模块
│   ├── base.py              # 配置基类
│   ├── llm_config.py        # LLM配置
│   ├── agent_config.py      # Agent配置
│   ├── tool_config.py       # 工具配置
│   ├── app_config.py        # 应用配置
│   └── toml_config.py       # TOML配置加载器
```

## 内置工具

### 基础工具
- **calculator**: 执行数学计算
- **file_ops**: 文件操作（读取、写入、列出文件等）
- **terminate**: 终止任务执行

## 配置说明

### TOML配置文件结构

```toml
[app]
name = "SimpleAgent"
version = "1.0.0"
debug = false
log_level = "INFO"

[llm]
model = "gpt-3.5-turbo"
api_key = ""  # 从环境变量OPENAI_API_KEY获取
base_url = "https://api.openai.com/v1"
max_tokens = 4096
temperature = 0.7
timeout = 30

[agent]
name = "SimpleAgent"
max_steps = 10
system_prompt_type = "basic_agent"
thinking_enabled = true
auto_terminate = true

[tools]
timeout = 30
max_retries = 3

[tools.windows]
enabled = true
safety_mode = true

[tools.file]
max_size = 10485760  # 10MB
allowed_extensions = [".txt", ".py", ".json", ".md"]

[prompts]
default_system_prompt = "basic_agent"
default_agent_prompt = "thinking"
```

## 开发

### 安装开发依赖

```bash
uv sync --dev
```

### 运行测试

```bash
python run.py test
```

### 代码格式化

```bash
black .
isort .
```

## 环境变量

- `OPENAI_API_KEY`: OpenAI API密钥（必需）
- `OPENAI_MODEL`: 模型名称（可选）
- `OPENAI_BASE_URL`: API基础URL（可选）
- `AGENT_NAME`: Agent名称（可选）
- `AGENT_MAX_STEPS`: 最大步数（可选）
- `AGENT_SYSTEM_PROMPT_TYPE`: 系统提示词类型（可选）

## 许可证

MIT License

# 项目设置指南

## 🔧 配置设置

### 1. 复制配置模板

```bash
cp config.toml.template config.toml
```

### 2. 编辑配置文件

编辑 `config.toml` 文件，填入你的实际配置：

```toml
[llm]
model = "your-model-name"
base_url = "your-api-endpoint"
api_key = "your-actual-api-key"  # 替换为你的真实API密钥
```

### 3. 环境变量方式（推荐）

你也可以使用环境变量来设置敏感信息：

```bash
export OPENAI_API_KEY="your-api-key"
export OPENAI_MODEL="your-model"
export AGENT_NAME="YourAgent"
```

## 🔒 安全注意事项

- ✅ **不要**将包含真实API密钥的 `config.toml` 文件提交到Git
- ✅ **使用** `config.toml.template` 作为模板
- ✅ **使用**环境变量存储敏感信息
- ✅ **检查** `.gitignore` 文件确保 `config.toml` 被忽略

## 🚀 快速开始

1. 复制配置模板：`cp config.toml.template config.toml`
2. 编辑配置文件，填入你的API密钥
3. 运行程序：`uv run python main.py demo`

## 📝 配置优先级

1. **环境变量** (最高优先级)
2. **config.toml** (默认)
3. **默认值** (最低优先级)

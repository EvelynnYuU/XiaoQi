#!/bin/bash
# ============================================================
# XiaoQi Agent - 语音交互启动脚本 (Linux/Mac)
# ============================================================
# 该脚本用于快速启动语音交互Agent
# 使用方法: chmod +x start_voice_agent.sh && ./start_voice_agent.sh

echo "========================================"
echo "XiaoQi Agent - 语音交互模式"
echo "========================================"
echo ""

# 切换到脚本所在目录
cd "$(dirname "$0")"

# 检查Python是否安装
if ! command -v python3 &> /dev/null && ! command -v python &> /dev/null; then
    echo "[错误] 未找到Python，请先安装Python 3.10+"
    exit 1
fi

# 使用python3或python命令
PYTHON_CMD="python3"
if ! command -v python3 &> /dev/null; then
    PYTHON_CMD="python"
fi

# 检查Python版本
echo "[检查] Python版本:"
$PYTHON_CMD --version

# 检查依赖是否安装
if ! $PYTHON_CMD -c "import langchain" 2>/dev/null; then
    echo "[提示] 正在安装依赖..."
    pip3 install langchain langchain-openai langgraph mcp pydantic python-dotenv toml requests || \
    pip install langchain langchain-openai langgraph mcp pydantic python-dotenv toml requests
    echo ""
fi

# 检查配置文件
if [ ! -f "config/config.toml" ]; then
    echo "[错误] 配置文件不存在: config/config.toml"
    echo "[提示] 请参考 config/config_template.toml 创建配置文件"
    exit 1
fi

# 启动语音Agent
echo "[启动] 正在启动语音交互Agent..."
echo "[提示] 输入 'exit' 退出程序"
echo "[提示] 使用 'voice:filename.wav' 进行语音输入"
echo "[提示] 或直接输入文本进行交互"
echo ""

$PYTHON_CMD -m app.cli.main --agent voice

# 程序结束
echo ""
echo "========================================"
echo "程序已退出"
echo "========================================"


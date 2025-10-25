@echo off
REM ============================================================
REM XiaoQi Agent - 语音交互启动脚本 (Windows)
REM ============================================================
REM 该脚本用于快速启动语音交互Agent
REM 双击即可运行

echo ========================================
echo XiaoQi Agent - 语音交互模式
echo ========================================
echo.

REM 切换到脚本所在目录
cd /d "%~dp0"

REM 检查Python是否安装
python --version >nul 2>&1
if errorlevel 1 (
    echo [错误] 未找到Python，请先安装Python 3.10+
    pause
    exit /b 1
)

REM 检查依赖是否安装
python -c "import langchain" >nul 2>&1
if errorlevel 1 (
    echo [提示] 正在安装依赖...
    pip install langchain langchain-openai langgraph mcp pydantic python-dotenv toml requests
    echo.
)

REM 检查配置文件
if not exist "config\config.toml" (
    echo [错误] 配置文件不存在: config\config.toml
    echo [提示] 请参考 config\config_template.toml 创建配置文件
    pause
    exit /b 1
)

REM 启动语音Agent
echo [启动] 正在启动语音交互Agent...
echo [提示] 输入 'exit' 退出程序
echo [提示] 使用 'voice:filename.wav' 进行语音输入
echo [提示] 或直接输入文本进行交互
echo.

python -m app.cli.main --agent voice

REM 程序结束
echo.
echo ========================================
echo 程序已退出
echo ========================================
pause


# 🪟 Windows-MCP (中文适配版)

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.13+](https://img.shields.io/badge/python-3.13+-blue.svg)](https://www.python.org/downloads/)
[![Windows](https://img.shields.io/badge/platform-Windows-lightgrey.svg)](https://www.microsoft.com/windows)
[![中文支持](https://img.shields.io/badge/中文支持-完整-green.svg)](https://github.com/EvelynnYuU/XiaoQi)

<div align="center">
  <h3>🌟 完美支持中文Windows系统的AI桌面自动化工具 🌟</h3>
</div>

一个轻量级的开源项目，用于将AI代理与Windows操作系统无缝集成。作为MCP服务器，它弥合了LLM与Windows操作系统之间的差距，允许代理执行**文件导航、应用程序控制、UI交互、QA测试**等任务。

## ✨ 主要特性

- **🖥️ 无缝Windows集成**：与Windows UI元素原生交互，打开应用程序，控制窗口，模拟用户输入等
- **🤖 支持任何LLM（可选视觉）**：与许多自动化工具不同，Windows MCP不依赖任何传统计算机视觉技术或特定微调模型；它适用于任何LLM，降低复杂性和设置时间
- **🛠️ 丰富的UI自动化工具集**：包括基本键盘、鼠标操作和捕获窗口/UI状态的工具
- **⚡ 轻量级和开源**：最小依赖项，易于设置，MIT许可证下提供完整源代码
- **🔧 可定制和可扩展**：轻松适应或扩展工具以满足您独特的自动化或AI集成需求
- **⚡ 实时交互**：操作之间的典型延迟（例如，从一个鼠标点击到下一个）范围为**1.5到2.3秒**，可能根据活动应用程序数量和系统负载以及LLM的推理速度略有不同
- **🌏 完美中文支持**：专门适配中文Windows系统，自动检测系统语言并适配

## 📋 系统要求

### UV包管理器
此MCP服务器需要[UV](https://github.com/astral-sh/uv)，一个快速的Python包管理器。

```bash
pip install uv
```

有关详细安装说明，请参阅[UV文档](https://github.com/astral-sh/uv#installation)。

### Python版本
- Python 3.13或更高版本

### 操作系统
- Windows 10/11（完美支持中文系统）

## 🚀 快速开始

### 1. 克隆仓库
```bash
git clone https://github.com/EvelynnYuU/XiaoQi.git
cd XiaoQi
```

### 2. 安装依赖
```bash
pip install uv
uv sync
```

### 3. 运行服务器
```bash
uv run main.py
```

## 🛠️ 可用工具

| 工具名称 | 描述 | 示例 |
|---------|------|------|
| **Launch-Tool** | 从Windows开始菜单按名称启动应用程序 | `记事本`, `计算器`, `chrome` |
| **Powershell-Tool** | 执行PowerShell命令并返回输出结果和状态码 | `Get-Process` |
| **State-Tool** | 捕获全面的桌面状态，包括焦点/打开的应用程序、交互式UI元素 | `use_vision=True` |
| **Clipboard-Tool** | 复制文本到剪贴板或检索当前剪贴板内容 | `copy`/`paste` 模式 |
| **Click-Tool** | 在特定坐标点击UI元素 | 支持左/右/中键和单/双/三击 |
| **Type-Tool** | 在输入字段、文本区域或焦点元素中输入文本 | `clear=True` 替换现有文本 |
| **Switch-Tool** | 切换到特定应用程序窗口并将其置于前台 | `记事本`, `计算器` |
| **Resize-Tool** | 调整特定应用程序窗口大小或移动到特定位置 | `WIDTHxHEIGHT` 或 `X,Y` |
| **Scroll-Tool** | 在特定坐标或当前鼠标位置滚动 | `wheel_times` 控制滚动量 |
| **Drag-Tool** | 从源坐标到目标坐标的拖放操作 | 移动文件、调整窗口大小 |
| **Move-Tool** | 将鼠标光标移动到特定坐标而不点击 | 悬停在元素上 |
| **Shortcut-Tool** | 使用键组合执行键盘快捷键 | `['ctrl', 'c']`, `['alt', 'tab']` |
| **Key-Tool** | 按下单个键盘键 | `enter`, `escape`, `tab`, `space` |
| **Wait-Tool** | 暂停执行指定持续时间（秒） | 等待应用程序加载 |
| **Scrape-Tool** | 获取网页内容并转换为markdown格式 | 提供完整URL |

## 🌏 中文系统支持

### ✅ 完美支持中文Windows系统

- **🔍 自动语言检测**：自动识别系统语言（中文简体/繁体/香港）
- **📊 智能列名适配**：支持中英文PowerShell输出列名自动检测
- **💬 中文错误信息**：提供友好的中文错误提示和反馈
- **🔤 编码处理**：正确处理中文输出编码，避免乱码问题
- **🎯 应用名称匹配**：支持中文应用名称的模糊匹配

### 支持的语言
- 🇨🇳 **中文简体** (zh-CN) - 完全支持
- 🇹🇼 **中文繁体** (zh-TW) - 完全支持
- 🇭🇰 **中文香港** (zh-HK) - 完全支持
- 🇺🇸 **英文系统** - 自动回退，完全兼容

## 📁 项目结构

```
Windows-MCP/
├── src/                    # 源代码目录
│   ├── desktop/            # 桌面服务模块
│   │   ├── service.py      # 核心桌面功能（中文适配）
│   │   ├── config.py       # 桌面配置
│   │   └── views.py        # 数据模型
│   └── tree/               # UI树模块
│       ├── service.py      # UI树服务
│       ├── config.py       # 树配置
│       ├── views.py        # 树数据模型
│       └── utils.py        # 工具函数
├── docs/                   # 文档目录
│   ├── README-中文版.md     # 中文版详细说明
│   ├── 中文系统适配说明.md   # 中文适配详细说明
│   └── ExportBlock-*.zip   # 比赛思路文档
├── main.py                 # 主程序入口
├── pyproject.toml         # 项目配置
├── manifest.json          # MCP清单
├── server.json            # 服务器配置
├── simple_chinese_test.py  # 中文兼容性测试
├── README.md              # 项目说明（本文件）
├── CONTRIBUTING.md        # 贡献指南
└── LICENSE.md             # 许可证
```

## 📚 文档

- 📖 [中文版详细说明](docs/README-中文版.md)
- 🔧 [中文系统适配说明](docs/中文系统适配说明.md)
- 💡 [比赛思路文档](docs/ExportBlock-*.zip)
- 🤝 [贡献指南](CONTRIBUTING.md)
- 📄 [许可证](LICENSE.md)

## 🔧 开发

### 贡献代码
我们欢迎贡献！请查看[CONTRIBUTING.md](CONTRIBUTING.md)了解详细信息。

### 代码风格
- 使用[Ruff](https://github.com/astral-sh/ruff)进行代码格式化和检查
- 遵循PEP 8命名约定
- 为函数签名添加类型提示
- **所有代码都有完整的中文注释**

### 测试
```bash
# 运行测试
pytest

# 运行中文兼容性测试
python simple_chinese_test.py
```

## 📄 许可证

本项目采用MIT许可证 - 查看[LICENSE.md](LICENSE.md)了解详细信息。

## 🤝 贡献

欢迎贡献！特别欢迎：
- 🐛 报告中文系统相关的问题
- 💡 提出中文适配的改进建议
- 🔧 贡献中文系统测试用例
- 📖 完善中文文档

## 📞 支持

如果您需要帮助：

- 📖 查看[中文适配说明](docs/中文系统适配说明.md)
- 🐛 [报告问题](https://github.com/EvelynnYuU/XiaoQi/issues)
- 💬 [讨论功能](https://github.com/EvelynnYuU/XiaoQi/discussions)

## 🙏 致谢

- 感谢原项目 [Windows-MCP](https://github.com/CursorTouch/Windows-MCP) 的贡献者
- 感谢所有中文系统测试用户的反馈
- 感谢开源社区的支持

## 🔄 与原版区别

| 特性 | 原版 | 中文适配版 |
|------|------|-----------|
| 中文系统支持 | ❌ 不支持 | ✅ 完美支持 |
| 列名检测 | ❌ 硬编码英文 | ✅ 智能中英文检测 |
| 错误信息 | ❌ 仅英文 | ✅ 中英文双语 |
| 编码处理 | ❌ 基础处理 | ✅ 完整UTF-8支持 |
| 应用名称匹配 | ❌ 仅英文应用 | ✅ 支持中文应用名 |
| 系统语言检测 | ❌ 无 | ✅ 自动检测 |

---

**⭐ 如果这个中文适配版本对您有帮助，请给我们一个星标！**

**🇨🇳 专为中文Windows用户打造的AI桌面自动化工具**
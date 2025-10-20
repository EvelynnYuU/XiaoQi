# 为Windows-MCP贡献代码
# 贡献指南文档

感谢您对为Windows-MCP贡献代码感兴趣！本文档提供了为该项目贡献代码的指南和说明。

## 目录

- [开始使用](#getting-started)  // 开始使用
  - [开发环境](#development-environment)  // 开发环境
  - [从源码安装](#installation-from-source)  // 从源码安装
- [开发工作流](#development-workflow)  // 开发工作流
  - [分支策略](#branching-strategy)  // 分支策略
  - [提交信息](#commit-messages)  // 提交信息
  - [代码风格](#code-style)  // 代码风格
  - [预提交钩子](#pre-commit-hooks)  // 预提交钩子
- [测试](#testing)  // 测试
  - [运行测试](#running-tests)  // 运行测试
  - [添加测试](#adding-tests)  // 添加测试
- [拉取请求](#pull-requests)  // 拉取请求
  - [创建拉取请求](#creating-a-pull-request)  // 创建拉取请求
  - [拉取请求模板](#pull-request-template)  // 拉取请求模板
- [文档](#documentation)  // 文档
- [发布流程](#release-process)  // 发布流程
- [获取帮助](#getting-help)  // 获取帮助

## 开始使用

### 开发环境

Windows-MCP需要：
- Python 3.13或更高版本

### 从源码安装

1. 在GitHub上Fork该仓库。
2. 本地克隆您的Fork：
   ```bash
   git clone https://github.com/YOUR_USERNAME/windows-MCP.git
   cd windows-mcp
   ```
3. 以开发模式安装包：
   ```bash
   pip install -e ".[dev,search]"
   ```
4. 设置预提交钩子：
   ```bash
   pip install pre-commit
   pre-commit install
   ```

## 开发工作流

### 分支策略

- `main`分支包含最新的稳定代码
- 从`main`创建功能分支，根据您要实现的功能命名：`feature/your-feature-name`
- 对于错误修复，MCP：`fix/bug-description`

### 提交信息

目前没有强制执行提交风格，请尽量保持您的提交信息具有信息性。

### 代码风格

我们使用[Ruff](https://github.com/astral-sh/ruff)进行代码格式化和代码检查。配置在`ruff.toml`中。

关键风格指南：
- 行长度：100个字符
- MCP双引号用于字符串
- 遵循PEP 8命名约定
- 为函数签名添加类型提示

### 预提交钩子

我们使用预提交钩子来确保在提交前代码质量。配置在`.pre-commit-config.yaml`中。

钩子将：
- 使用Ruff格式化代码
- 运行代码检查
- 检查并修复尾随空白
- 确保文件以换行符结尾
- 验证YAML文件
- 检查大文件
- 移除调试语句

## 测试

### 运行测试

使用pytest运行测试套件：

```bash
pytest
```

运行特定测试类别：

```bash
pytest tests/
```

### 添加测试

- 在`tests/unit/`中为新功能添加单元测试
- 对于慢速或依赖网络的测试，用`@pytest.mark.slow`或`@pytest.mark.integration`标记
- 目标是对新代码进行高测试覆盖率

## 拉取请求

### 创建拉取请求

1. 确保您的代码通过所有测试和预提交钩子
2. 将更改推送到您的Fork
3. 向主仓库提交拉取请求
4. 遵循拉取请求模板

## 文档

- 为新修改或修改的函数、类和方法更新文档字符串
- MCP Google风格文档字符串：
  ```python
  def function_name(param1: type, param2: type) -> return_type:
      """简短描述。

      如果需要，更长的描述。

      Args:
          param1: param1的描述
          param2: param2的描述

      Returns:
          返回值的描述

      Raises:
          ExceptionType: 何时以及为什么引发此异常
      """
  ```
- 为用户面向的更改更新README.md

## 获取帮助

如果您需要帮助：

- 打开问题讨论
- 联系维护者
- 查看现有代码示例

感谢您为Windows-MCP贡献代码！
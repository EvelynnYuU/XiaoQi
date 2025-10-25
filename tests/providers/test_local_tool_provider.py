"""Tests for the LocalToolsProvider and LocalFileOpsTool."""

from __future__ import annotations

import asyncio
from pathlib import Path

import pytest
from pydantic import ValidationError

from app.providers.local import LocalFileOpsTool, LocalToolsProvider


def _invoke(tool: LocalFileOpsTool, payload: dict) -> str:
    return asyncio.run(tool.ainvoke(payload))


def _provider_setup(provider: LocalToolsProvider) -> None:
    asyncio.run(provider.setup())


def test_file_ops_write_and_read(tmp_path: Path) -> None:
    tool = LocalFileOpsTool(root_dir=tmp_path)

    write_msg = _invoke(
        tool,
        {"operation": "write", "path": "demo.txt", "content": "hello world"},
    )
    assert "成功写入文件" in write_msg

    read_msg = _invoke(tool, {"operation": "read", "path": "demo.txt"})
    assert "文件内容" in read_msg
    assert "hello world" in read_msg


def test_file_ops_list_and_exists(tmp_path: Path) -> None:
    nested = tmp_path / "folder"
    nested.mkdir()
    (nested / "file.txt").write_text("data", encoding="utf-8")

    tool = LocalFileOpsTool(root_dir=tmp_path)

    list_msg = _invoke(tool, {"operation": "list", "path": "folder"})
    assert "[FILE] file.txt" in list_msg

    exists_msg = _invoke(tool, {"operation": "exists", "path": "folder/file.txt"})
    assert "存在" in exists_msg

    missing_msg = _invoke(tool, {"operation": "exists", "path": "missing.txt"})
    assert "不存在" in missing_msg


def test_file_ops_schema_validation_requires_fields() -> None:
    with pytest.raises(ValidationError):
        args_model = LocalFileOpsTool.args_schema
        args_model(operation="read")  # type: ignore[call-arg]


def test_write_without_content_returns_error(tmp_path: Path) -> None:
    tool = LocalFileOpsTool(root_dir=tmp_path)
    message = _invoke(tool, {"operation": "write", "path": "foo.txt"})
    assert "需要提供content" in message


def test_provider_exposes_tool(tmp_path: Path) -> None:
    provider = LocalToolsProvider(root_dir=tmp_path)
    _provider_setup(provider)
    tools = provider.get_tools()
    assert tools
    assert provider.get_tool("file_ops") is tools[0]

    result = _invoke(tools[0], {"operation": "list", "path": "."})
    assert "目录内容" in result


def test_copy_move_delete_operations(tmp_path: Path) -> None:
    tool = LocalFileOpsTool(root_dir=tmp_path)
    source = tmp_path / "demo.txt"
    source.write_text("hello", encoding="utf-8")

    copy_msg = _invoke(
        tool,
        {
            "operation": "copy",
            "path": "demo.txt",
            "destination": "demo_copy.txt",
        },
    )
    assert "已复制" in copy_msg
    assert (tmp_path / "demo_copy.txt").exists()

    move_msg = _invoke(
        tool,
        {
            "operation": "move",
            "path": "demo_copy.txt",
            "destination": "moved/demo_renamed.txt",
        },
    )
    assert "已移动" in move_msg
    moved_path = tmp_path / "moved" / "demo_renamed.txt"
    assert moved_path.exists()

    delete_msg = _invoke(tool, {"operation": "delete", "path": "moved/demo_renamed.txt"})
    assert "已删除文件" in delete_msg
    assert not moved_path.exists()

    source = tmp_path / "rename_me.txt"
    source.write_text("content", encoding="utf-8")
    rename_msg = _invoke(
        tool,
        {
            "operation": "rename",
            "path": "rename_me.txt",
            "rename": "renamed.txt",
        },
    )
    assert "已移动" in rename_msg
    assert (tmp_path / "renamed.txt").exists()

    nested = tmp_path / "nested"
    (nested / "file.txt").parent.mkdir(parents=True, exist_ok=True)
    (nested / "file.txt").write_text("data", encoding="utf-8")
    recursive_msg = _invoke(
        tool,
        {
            "operation": "delete",
            "path": "nested",
            "recursive": True,
        },
    )
    assert "已递归删除目录" in recursive_msg
    assert not nested.exists()


def test_directory_info_search_and_resolve(tmp_path: Path) -> None:
    tool = LocalFileOpsTool(root_dir=tmp_path)

    mkdir_msg = _invoke(tool, {"operation": "mkdir", "path": "logs/data"})
    assert "已创建目录" in mkdir_msg
    target_dir = tmp_path / "logs" / "data"
    assert target_dir.exists()

    sample_file = target_dir / "entry.txt"
    sample_file.write_text("sample", encoding="utf-8")

    info_msg = _invoke(tool, {"operation": "info", "path": "logs/data"})
    assert "文件信息" in info_msg

    search_msg = _invoke(
        tool,
        {
            "operation": "search",
            "path": "logs",
            "pattern": "*.txt",
        },
    )
    assert "entry.txt" in search_msg

    resolve_msg = _invoke(
        tool,
        {
            "operation": "resolve",
            "path": "logs/../logs/data/entry.txt",
        },
    )
    assert str(sample_file) in resolve_msg

    remove_dir_msg = _invoke(tool, {"operation": "remove_dir", "path": "logs/data"})
    assert "目录非空" in remove_dir_msg

    _invoke(tool, {"operation": "delete", "path": "logs/data/entry.txt"})
    remove_dir_msg = _invoke(tool, {"operation": "remove_dir", "path": "logs/data"})
    assert "已删除空目录" in remove_dir_msg

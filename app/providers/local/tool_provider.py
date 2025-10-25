"""Local tool provider exposing built-in file operations to LangChain agents."""

from __future__ import annotations

import asyncio
from datetime import datetime
import shutil
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Type

from langchain.tools import BaseTool
from pydantic import BaseModel, Field, PrivateAttr

from app.core_agent import BaseToolProvider


class FileOpsArgs(BaseModel):
    """Arguments for local file operations."""

    operation: str = Field(
        ..., description="Operation to run: read, write, list, or exists."
    )
    path: str = Field(..., description="Target file or directory path.")
    content: Optional[str] = Field(
        default=None, description="Content to write when operation is 'write'."
    )
    destination: Optional[str] = Field(
        default=None,
        description="Destination path for copy/move style operations.",
    )
    rename: Optional[str] = Field(
        default=None,
        description="Optional new filename when performing rename/move without destination.",
    )
    pattern: Optional[str] = Field(
        default=None,
        description="Glob pattern used for search/find/glob operations.",
    )
    recursive: bool = Field(
        default=False,
        description="Whether destructive operations should recurse into directories.",
    )


class LocalFileOpsTool(BaseTool):
    """LangChain BaseTool implementing basic filesystem operations."""

    name: str = "file_ops"
    description: str = (
        "Read, write, list, or check existence of files relative to the workspace."
    )
    args_schema: ClassVar[Type[BaseModel]] = FileOpsArgs

    _root_dir: PrivateAttr[Optional[Path]] = PrivateAttr(default=None)

    def __init__(self, *, root_dir: Optional[Path] = None) -> None:
        super().__init__()
        self._root_dir = Path(root_dir) if root_dir else None

    def _run(self, **kwargs: Dict) -> str:  # pragma: no cover - sync path unused
        raise RuntimeError("file_ops must be awaited; use async execution")

    async def _arun(self, **kwargs: Dict) -> str:
        args = self.args_schema(**kwargs)
        return await asyncio.to_thread(self._execute, args)

    def _execute(self, args: FileOpsArgs) -> str:
        path = self._resolve_path(args.path)
        operation = args.operation.lower()

        if operation == "read":
            return self._read_file(path)
        if operation == "write":
            return self._write_file(path, args.content)
        if operation == "list":
            return self._list_path(path)
        if operation == "exists":
            return self._exists(path)
        if operation in {"copy", "duplicate"}:
            return self._copy(path, args.destination)
        if operation in {"move", "rename"}:
            return self._move(path, args.destination, args.rename)
        if operation in {"delete", "remove", "trash"}:
            return self._delete(path, recursive=args.recursive)
        if operation in {"mkdir", "create_dir"}:
            return self._mkdir(path)
        if operation in {"remove_dir"}:
            return self._remove_dir(path)
        if operation in {"info", "stat", "metadata"}:
            return self._info(path)
        if operation in {"search", "find", "glob"}:
            return self._search(path, args.pattern)
        if operation in {"resolve", "normalize"}:
            return self._resolve(path)

        raise ValueError(f"Unsupported operation: {args.operation}")

    def _resolve_path(self, raw_path: str) -> Path:
        path = Path(raw_path)
        root = self._root_dir
        if not path.is_absolute() and root:
            path = root / path
        return path

    def _read_file(self, path: Path) -> str:
        if not path.exists():
            return f"文件不存在: {path}"
        if not path.is_file():
            return f"路径不是文件: {path}"
        content = path.read_text(encoding="utf-8")
        return f"文件内容:\n{content}"

    def _write_file(self, path: Path, content: Optional[str]) -> str:
        if content is None:
            return "写入操作需要提供content参数"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
        return f"成功写入文件: {path}"

    def _list_path(self, path: Path) -> str:
        if not path.exists():
            return f"路径不存在: {path}"
        if path.is_file():
            return f"这是一个文件: {path}"
        entries = []
        for item in sorted(path.iterdir()):
            prefix = "[DIR]" if item.is_dir() else "[FILE]"
            entries.append(f"{prefix} {item.name}")
        joined = "\n".join(entries) if entries else "(empty)"
        return f"目录内容:\n{joined}"

    def _exists(self, path: Path) -> str:
        return f"路径 {'存在' if path.exists() else '不存在'}: {path}"

    def _copy(self, source: Path, destination: Optional[str]) -> str:
        if destination is None:
            return "复制操作需要提供 destination 参数"
        dest_path = self._resolve_path(destination)
        if not source.exists():
            return f"源路径不存在: {source}"
        if source.is_dir():
            if dest_path.exists():
                return f"目标路径已存在: {dest_path}"
            shutil.copytree(source, dest_path)
        else:
            dest_path.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(source, dest_path)
        return f"已复制 {source} -> {dest_path}"

    def _move(self, source: Path, destination: Optional[str], rename: Optional[str]) -> str:
        if destination is None:
            if rename:
                destination = str(source.parent / rename)
            else:
                return "移动操作需要提供 destination 或 rename 参数"
        dest_path = self._resolve_path(destination)
        if not source.exists():
            return f"源路径不存在: {source}"
        dest_path.parent.mkdir(parents=True, exist_ok=True)
        shutil.move(str(source), str(dest_path))
        return f"已移动 {source} -> {dest_path}"

    def _delete(self, target: Path, recursive: bool) -> str:
        if not target.exists():
            return f"路径不存在: {target}"
        if target.is_dir():
            if recursive:
                shutil.rmtree(target)
                return f"已递归删除目录: {target}"
            return f"目录 {target} 非空或需 recursive=True"
        target.unlink()
        return f"已删除文件: {target}"

    def _mkdir(self, target: Path) -> str:
        target.mkdir(parents=True, exist_ok=True)
        return f"已创建目录: {target}"

    def _remove_dir(self, target: Path) -> str:
        if not target.exists():
            return f"目录不存在: {target}"
        if not target.is_dir():
            return f"路径不是目录: {target}"
        try:
            target.rmdir()
        except OSError:
            return f"目录非空: {target}"
        return f"已删除空目录: {target}"

    def _info(self, target: Path) -> str:
        if not target.exists():
            return f"路径不存在: {target}"
        stats = target.stat()
        info = {
            "path": str(target),
            "is_dir": target.is_dir(),
            "size": stats.st_size,
            "modified": datetime.fromtimestamp(stats.st_mtime).isoformat(),
        }
        return f"文件信息: {info}"

    def _search(self, base: Path, pattern: Optional[str]) -> str:
        if not base.exists():
            return f"路径不存在: {base}"
        if not pattern:
            pattern = "*"
        hits = sorted(base.rglob(pattern)) if base.is_dir() else []
        if not hits:
            return f"未找到匹配项 (pattern={pattern})"
        rendered = [str(hit) for hit in hits]
        return "搜索结果:\n" + "\n".join(rendered)

    def _resolve(self, target: Path) -> str:
        return f"规范路径: {target.resolve()}"


class LocalToolsProvider(BaseToolProvider):
    """Provides local LangChain tools such as file operations."""

    def __init__(self, *, root_dir: Optional[Path] = None) -> None:
        self.root_dir = Path(root_dir) if root_dir else None
        self._tools: List[BaseTool] = []
        self._tool_map: Dict[str, BaseTool] = {}

    async def setup(self) -> None:
        if self._tools:
            return
        file_ops = LocalFileOpsTool(root_dir=self.root_dir)
        self._tools = [file_ops]
        self._tool_map = {tool.name: tool for tool in self._tools}

    def get_tools(self) -> List[BaseTool]:
        return list(self._tools)

    def get_tool(self, name: str) -> Optional[BaseTool]:
        return self._tool_map.get(name)

    async def aclose(self) -> None:
        self._tools = []
        self._tool_map = {}

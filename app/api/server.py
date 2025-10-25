"""FastAPI application serving the web UI and MCP automation endpoints."""

from __future__ import annotations

import asyncio
import json
from contextlib import redirect_stderr, redirect_stdout
import io
from dataclasses import dataclass
from typing import Dict, Optional
from uuid import uuid4

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from app.cli.main import build_agent
from app.config_loader.loader import ROOT_DIR

STATIC_DIR = ROOT_DIR / "web"

app = FastAPI(title="Web API", version="0.1")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

if STATIC_DIR.exists():
    app.mount("/web", StaticFiles(directory=STATIC_DIR, html=True), name="web")
    assets_dir = STATIC_DIR / "assets"
    if assets_dir.exists():
        app.mount("/assets", StaticFiles(directory=assets_dir), name="web-assets")


class ChatRequest(BaseModel):
    prompt: str = Field(..., description="User instruction")
    agent: str = Field("planner", description="Agent identifier: planner/mcp/local")
    config: Optional[str] = Field(None, description="Optional config path override")


class ChatInitResponse(BaseModel):
    session_id: str


class _QueueStream(io.TextIOBase):
    """File-like object that forwards lines to an asyncio queue."""

    def __init__(self, queue: "asyncio.Queue[dict]", loop: asyncio.AbstractEventLoop) -> None:
        super().__init__()
        self.queue = queue
        self.loop = loop
        self._buffer = ""

    def write(self, data: str) -> int:  # pragma: no cover - FastAPI runtime
        self._buffer += data
        while "\n" in self._buffer:
            line, self._buffer = self._buffer.split("\n", 1)
            line = line.rstrip()
            if line:
                self.loop.call_soon_threadsafe(
                    self.queue.put_nowait,
                    {"type": "log", "payload": line},
                )
        return len(data)

    def flush(self) -> None:  # pragma: no cover - FastAPI runtime
        if self._buffer.strip():
            self.loop.call_soon_threadsafe(
                self.queue.put_nowait,
                {"type": "log", "payload": self._buffer.strip()},
            )
        self._buffer = ""


@dataclass
class SessionState:
    queue: "asyncio.Queue[Optional[dict]]"
    task: asyncio.Task


_sessions: Dict[str, SessionState] = {}


async def _run_agent_stream(
    session_id: str,
    queue: "asyncio.Queue[Optional[dict]]",
    prompt: str,
    agent_name: str,
    config: Optional[str],
) -> None:
    agent = build_agent(agent_name, config)
    loop = asyncio.get_running_loop()
    stream = _QueueStream(queue, loop)
    try:
        with redirect_stdout(stream), redirect_stderr(stream):
            result = await agent.arun(prompt)
            await queue.put({"type": "final", "payload": result})
    except asyncio.CancelledError:
        await queue.put({"type": "error", "payload": "会话已暂停"})
        raise
    except Exception as exc:  # pragma: no cover - runtime errors surfaced to client
        await queue.put({"type": "error", "payload": str(exc)})
    finally:
        await agent.aclose()
        await queue.put(None)


async def _sse_event_generator(session_id: str):
    session = _sessions.get(session_id)
    if not session:
        yield _format_sse({"type": "error", "payload": "session not found"})
        return

    queue = session.queue
    try:
        while True:
            item = await queue.get()
            if item is None:
                break
            yield _format_sse(item)
    finally:
        state = _sessions.pop(session_id, None)
        if state and not state.task.done():
            state.task.cancel()


def _format_sse(payload: dict) -> bytes:
    return f"data: {json.dumps(payload, ensure_ascii=False)}\n\n".encode("utf-8")


@app.get("/", response_class=FileResponse)
async def root() -> FileResponse:
    if not STATIC_DIR.exists():
        raise HTTPException(status_code=404, detail="Web assets not found. Ensure /web exists.")
    return FileResponse(STATIC_DIR / "index.html")


@app.post("/api/chat", response_model=ChatInitResponse)
async def chat_endpoint(payload: ChatRequest) -> ChatInitResponse:
    if not payload.prompt.strip():
        raise HTTPException(status_code=400, detail="prompt must not be empty")

    session_id = uuid4().hex
    queue: "asyncio.Queue[Optional[dict]]" = asyncio.Queue()
    task = asyncio.create_task(
        _run_agent_stream(session_id, queue, payload.prompt.strip(), payload.agent, payload.config)
    )
    _sessions[session_id] = SessionState(queue=queue, task=task)
    return ChatInitResponse(session_id=session_id)


@app.get("/api/stream/{session_id}")
async def stream_logs(session_id: str) -> StreamingResponse:
    if session_id not in _sessions:
        raise HTTPException(status_code=404, detail="session not found")

    generator = _sse_event_generator(session_id)
    return StreamingResponse(generator, media_type="text/event-stream")


@app.delete("/api/session/{session_id}")
async def cancel_session(session_id: str) -> dict:
    state = _sessions.get(session_id)
    if not state:
        raise HTTPException(status_code=404, detail="session not found")

    if state.task.done():
        return {"status": "finished"}

    state.task.cancel()
    return {"status": "cancelling"}


@app.on_event("shutdown")
async def shutdown_cleanup() -> None:
    pending = []
    for session_id, state in list(_sessions.items()):
        if not state.task.done():
            state.task.cancel()
            pending.append(state.task)
    _sessions.clear()
    if pending:
        await asyncio.gather(*pending, return_exceptions=True)

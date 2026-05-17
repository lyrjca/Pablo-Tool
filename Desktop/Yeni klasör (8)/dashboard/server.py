"""
God-Mode AI Red Team Agent — Dashboard Server
==============================================
FastAPI + WebSocket ilə real-time monitoring dashboard.
Agent hadisələrini canlı olaraq brauzerdə göstərir.
"""

import json
import logging
from datetime import datetime
from pathlib import Path
from typing import List

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles

logger = logging.getLogger("redteam.dashboard")

app = FastAPI(title="GhostRecon Dashboard", version="1.0")

# Static fayllar
STATIC_DIR = Path(__file__).parent / "static"
if STATIC_DIR.exists():
    app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")

# Aktiv WebSocket əlaqələri
connections: List[WebSocket] = []
# Hadisə tarixi (son 100)
event_history: List[dict] = []


@app.get("/", response_class=HTMLResponse)
async def root():
    """Dashboard HTML səhifəsini qaytar."""
    index_path = STATIC_DIR / "index.html"
    if index_path.exists():
        return index_path.read_text(encoding="utf-8")
    return "<h1>Dashboard static fayllar tapılmadı</h1>"


@app.websocket("/ws")
async def websocket_endpoint(ws: WebSocket):
    """WebSocket əlaqəsi — real-time hadisə stream."""
    await ws.accept()
    connections.append(ws)
    logger.info(f"WebSocket qoşuldu. Aktiv: {len(connections)}")

    # Tarixi göndər
    for event in event_history[-50:]:
        await ws.send_json(event)

    try:
        while True:
            # Client-dən mesaj gözlə (keep-alive)
            await ws.receive_text()
    except WebSocketDisconnect:
        connections.remove(ws)
        logger.info(f"WebSocket ayrıldı. Aktiv: {len(connections)}")


async def broadcast_event(event: dict):
    """Bütün qoşulmuş client-lərə hadisə göndər."""
    event_history.append(event)
    if len(event_history) > 200:
        event_history.pop(0)

    dead = []
    for ws in connections:
        try:
            await ws.send_json(event)
        except Exception:
            dead.append(ws)
    for ws in dead:
        connections.remove(ws)


@app.get("/api/status")
async def api_status():
    """Son skan statusu."""
    try:
        from memory.database import AgentDatabase
        async with AgentDatabase("agent_brain.db") as db:
            return await db.get_scan_summary()
    except Exception as e:
        return {"error": str(e)}


@app.get("/api/events")
async def api_events():
    """Son hadisələr."""
    return event_history[-50:]

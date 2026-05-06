# NexusEye — Copyright (c) 2026 mrceha (https://github.com/mrceha)
# Licensed under AGPL-3.0. See LICENSE and NOTICE files.
# Attribution required — see NOTICE for terms.

"""
NexusEye — WebSocket for Real-Time Scan Updates
"""
import asyncio
import json
import logging
from uuid import UUID

from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from sqlalchemy import select
from jose import JWTError, jwt

from backend.config import get_settings
from backend.models.database import async_session, Scan, User

settings = get_settings()
logger = logging.getLogger("nexuseye.ws")
router = APIRouter()


class ConnectionManager:
    def __init__(self):
        self.active: dict[str, list[WebSocket]] = {}

    async def connect(self, scan_id: str, websocket: WebSocket):
        await websocket.accept()
        if scan_id not in self.active:
            self.active[scan_id] = []
        self.active[scan_id].append(websocket)

    def disconnect(self, scan_id: str, websocket: WebSocket):
        if scan_id in self.active:
            self.active[scan_id] = [ws for ws in self.active[scan_id] if ws != websocket]
            if not self.active[scan_id]:
                del self.active[scan_id]

    async def broadcast(self, scan_id: str, data: dict):
        if scan_id in self.active:
            dead = []
            for ws in self.active[scan_id]:
                try:
                    await ws.send_json(data)
                except Exception:
                    dead.append(ws)
            for ws in dead:
                self.disconnect(scan_id, ws)


manager = ConnectionManager()


@router.websocket("/ws/scan/{scan_id}")
async def scan_websocket(websocket: WebSocket, scan_id: str):
    """WebSocket endpoint for real-time scan progress."""
    # Auth check via query param
    token = websocket.query_params.get("token")
    if not token:
        await websocket.close(code=4001)
        return

    try:
        payload = jwt.decode(token, settings.JWT_SECRET, algorithms=[settings.JWT_ALGORITHM])
        user_id = payload.get("sub")
        if not user_id:
            await websocket.close(code=4001)
            return
    except JWTError:
        await websocket.close(code=4001)
        return

    await manager.connect(scan_id, websocket)

    try:
        while True:
            # Poll scan status every 2 seconds
            async with async_session() as session:
                result = await session.execute(
                    select(Scan).where(Scan.id == UUID(scan_id))
                )
                scan = result.scalar_one_or_none()

                if scan:
                    total = scan.total_hosts or 1
                    progress = (scan.scanned_hosts / total * 100) if total > 0 else 0
                    await websocket.send_json({
                        "type": "progress",
                        "scan_id": scan_id,
                        "status": scan.status.value if hasattr(scan.status, 'value') else scan.status,
                        "scanned_hosts": scan.scanned_hosts,
                        "total_hosts": scan.total_hosts,
                        "open_ports_found": scan.open_ports_found,
                        "devices_found": scan.devices_found,
                        "progress_percent": round(progress, 1),
                    })

                    if scan.status in ("completed", "failed", "cancelled"):
                        await websocket.send_json({"type": "complete", "status": scan.status.value if hasattr(scan.status, 'value') else scan.status})
                        break

            await asyncio.sleep(2)
    except WebSocketDisconnect:
        pass
    finally:
        manager.disconnect(scan_id, websocket)

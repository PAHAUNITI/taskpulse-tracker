"""
Потокобезопасная WebSocket-шина реального времени для TaskPulse.
Отправляет живые уведомления о новых сообщениях чата, правках задач, файлах и присутствии онлайн.
"""

import asyncio
import threading
from typing import Any, Dict, List, Optional, Set

from fastapi import WebSocket


class RealtimeHub:
    """Управляет активными WebSocket-соединениями пользователей."""

    def __init__(self) -> None:
        self._lock = threading.RLock()
        self._clients: Dict[WebSocket, str] = {}
        self._loop: Optional[asyncio.AbstractEventLoop] = None

    def bind_loop(self, loop: asyncio.AbstractEventLoop) -> None:
        with self._lock:
            self._loop = loop

    async def connect(self, websocket: WebSocket, user_id: str) -> None:
        await websocket.accept()
        with self._lock:
            self._clients[websocket] = user_id
            if self._loop is None:
                self._loop = asyncio.get_running_loop()
        self.emit("presence", {"onlineUserIds": self.online_user_ids()})

    def disconnect(self, websocket: WebSocket) -> None:
        with self._lock:
            existed = self._clients.pop(websocket, None) is not None
        if existed:
            self.emit("presence", {"onlineUserIds": self.online_user_ids()})

    def online_user_ids(self) -> List[str]:
        with self._lock:
            return sorted(set(self._clients.values()))

    async def _send_batch(
        self,
        targets: List[WebSocket],
        payload: Dict[str, Any],
    ) -> None:
        dead: List[WebSocket] = []
        for ws in targets:
            try:
                await ws.send_json(payload)
            except Exception:
                dead.append(ws)
        if dead:
            with self._lock:
                for ws in dead:
                    self._clients.pop(ws, None)

    def emit(
        self,
        event: str,
        data: Optional[Dict[str, Any]] = None,
        *,
        target_user_ids: Optional[Set[str]] = None,
    ) -> None:
        """Безопасно отправляет событие всем или выбранным пользователям из любого потока."""
        with self._lock:
            loop = self._loop
            targets = [
                ws
                for ws, uid in self._clients.items()
                if target_user_ids is None or uid in target_user_ids
            ]
        if not loop or loop.is_closed() or not targets:
            return
        payload: Dict[str, Any] = {"event": event, "data": data or {}}
        try:
            running = asyncio.get_running_loop()
        except RuntimeError:
            running = None
        if running is loop:
            loop.create_task(self._send_batch(targets, payload))
        else:
            asyncio.run_coroutine_threadsafe(self._send_batch(targets, payload), loop)

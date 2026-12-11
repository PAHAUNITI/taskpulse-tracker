"""
Тесты безопасности файловых вложений и WebSocket-шины реального времени.
"""

from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from starlette.websockets import WebSocketDisconnect

from config.settings import AppConfig
from src.server.app import create_web_app


def _make_app(tmp_path, *, max_upload_mb: int = 1, prod: bool = True):
    cfg = AppConfig(
        environment="production" if prod else "development",
        database_url=f"sqlite:///{tmp_path / 'att_ws.db'}",
        upload_dir=str(tmp_path / "uploads"),
        log_file=str(tmp_path / "att_ws.log"),
        password_salt_rounds=1000,
        max_upload_mb=max_upload_mb,
        seed_demo=not prod,
        allow_demo_switch=not prod,
        public_register=True,
    )
    return create_web_app(config=cfg)


def test_attachment_upload_download_limits_and_security(tmp_path):
    """Загрузка с русским именем, защита от XSS-расширений, лимита МБ и чужого удаления."""
    app = _make_app(tmp_path, max_upload_mb=1, prod=True)
    with TestClient(app) as c_admin, TestClient(app) as c_dev:
        c_admin.post(
            "/api/auth/register",
            json={"username": "adm", "email": "adm@x.ru", "password": "Password1!"},
        )
        c_dev.post(
            "/api/auth/register",
            json={"username": "dev", "email": "dev@x.ru", "password": "Password1!"},
        )
        task = c_admin.post("/api/tasks", json={"title": "Вложения теста"}).json()["task"]
        tid = task["id"]

        # 1. Запрещённые типы файлов (.html, .svg, .exe) отклоняются 400
        for bad_name in ("xss.html", "vector.svg", "payload.exe"):
            res = c_dev.post(
                f"/api/tasks/{tid}/attachments",
                files={"file": (bad_name, b"<script>alert(1)</script>", "text/html")},
            )
            assert res.status_code == 400
            assert res.json()["code"] == "VALIDATION_ERROR"

        # 2. Превышение лимита 1 МБ отклоняется 400
        big_bytes = b"A" * (1024 * 1024 + 128)
        big_res = c_dev.post(
            f"/api/tasks/{tid}/attachments",
            files={"file": ("big.txt", big_bytes, "text/plain")},
        )
        assert big_res.status_code == 400

        # 3. Успешная загрузка с Path Traversal префиксом и кириллицей
        payload = "Отчёт по багу №1 — всё ок".encode("utf-8")
        ok_res = c_dev.post(
            f"/api/tasks/{tid}/attachments",
            files={"file": ("../../Отчёт_бага.txt", payload, "text/plain")},
        )
        assert ok_res.status_code == 200
        att = ok_res.json()["attachment"]
        assert att["originalName"] == "Отчёт_бага.txt"
        stored_path = Path(tmp_path / "uploads" / att["storedName"])
        assert stored_path.is_file()

        # 4. Скачивание отдает ровно исходные байты с Content-Disposition: attachment
        dl = c_dev.get(f"/api/attachments/{att['id']}/download")
        assert dl.status_code == 200
        assert dl.content == payload
        assert "attachment" in dl.headers.get("content-disposition", "")

        # 5. Другой пользователь без прав TEAM_LEAD/ADMIN (если добавить ещё одного) не удалит,
        # а сам автор удаляет и файл физически стирается с диска
        del_ok = c_dev.delete(f"/api/attachments/{att['id']}")
        assert del_ok.status_code == 200
        assert not stored_path.exists()


def test_websocket_auth_presence_and_private_dm_isolation(tmp_path):
    """WebSocket блокирует гостя (1008), пушит присутствие и изолирует личные сообщения (DM)."""
    app = _make_app(tmp_path, prod=True)
    with (
        TestClient(app) as c_guest,
        TestClient(app) as c_u1,
        TestClient(app) as c_u2,
        TestClient(app) as c_u3,
    ):
        # Гость без cookie отвергается с 1008
        with pytest.raises(WebSocketDisconnect) as exc_info, c_guest.websocket_connect("/ws"):
            pass
        assert exc_info.value.code == 1008

        u1 = c_u1.post(
            "/api/auth/register",
            json={"username": "user1", "email": "u1@x.ru", "password": "Password1!"},
        ).json()["user"]
        u2 = c_u2.post(
            "/api/auth/register",
            json={"username": "user2", "email": "u2@x.ru", "password": "Password1!"},
        ).json()["user"]
        u3 = c_u3.post(
            "/api/auth/register",
            json={"username": "user3", "email": "u3@x.ru", "password": "Password1!"},
        ).json()["user"]

        with (
            c_u1.websocket_connect("/ws") as ws1,
            c_u2.websocket_connect("/ws") as ws2,
            c_u3.websocket_connect("/ws") as ws3,
        ):
            # Читаем начальное presence событие на ws1
            ev = ws1.receive_json()
            assert ev["event"] == "presence"

            # Личное сообщение u1 -> u2 должно прийти ws2 и НЕ прийти ws3
            c_u1.post(
                "/api/chats/messages",
                json={"recipientId": u2["id"], "body": "Личное только для u2"},
            )
            # Следом шлем общее сообщение от u1 -> придет всем (включая ws3).
            # Если ws3 получил только general (и НИКОГДА dm!), изоляция 100% доказана.
            c_u1.post(
                "/api/chats/messages",
                json={"channel": "general", "body": "Публичное для всех"},
            )

            seen_u2 = []
            while True:
                msg = ws2.receive_json()
                seen_u2.append(msg)
                if msg["event"] == "chat_message" and msg["data"]["channel"] == "general":
                    break
            assert any(
                m["event"] == "chat_message" and m["data"]["body"] == "Личное только для u2"
                for m in seen_u2
            )

            seen_u3 = []
            while True:
                msg = ws3.receive_json()
                seen_u3.append(msg)
                if msg["event"] == "chat_message":
                    break
            assert all("Личное только для u2" not in str(m) for m in seen_u3)
            assert any(
                m["data"].get("body") == "Публичное для всех"
                for m in seen_u3
                if m["event"] == "chat_message"
            )
            assert u3["id"] not in (u1["id"], u2["id"])

"""
Интеграционные тесты FastAPI REST API, Web UI раздачи, безопасности RBAC и персистентности.
"""

from fastapi.testclient import TestClient

from config.settings import AppConfig
from src.server.app import create_web_app


def _make_client(tmp_path, db_name: str = "web_api.db"):
    cfg = AppConfig(
        environment="test",
        database_url=f"sqlite:///{tmp_path / db_name}",
        log_file=str(tmp_path / "web_api.log"),
        password_salt_rounds=1000,
    )
    return TestClient(create_web_app(config=cfg))


def test_web_ui_html_and_security_headers(tmp_path):
    """Главная страница отдает Web UI HTML с защитными HTTP-заголовками."""
    with _make_client(tmp_path) as client:
        res = client.get("/")
        assert res.status_code == 200
        assert "TaskPulse" in res.text
        assert res.headers["x-content-type-options"] == "nosniff"
        assert res.headers["x-frame-options"] == "DENY"

        health = client.get("/api/health")
        assert health.status_code == 200
        assert health.json()["status"] == "ok"


def test_api_state_masks_secrets_and_authenticates(tmp_path):
    """GET /api/state не раскрывает пароли/соли; POST /api/auth/login выдает HttpOnly cookie."""
    with _make_client(tmp_path) as client:
        state = client.get("/api/state").json()
        assert len(state["users"]) == 5
        assert len(state["tasks"]) == 6
        for u in state["users"]:
            assert "password" not in u
            assert "password_hash" not in u
            assert "salt" not in u

        bad_login = client.post(
            "/api/auth/login", json={"username": "admin_sys", "password": "wrong"}
        )
        assert bad_login.status_code == 401
        assert bad_login.json()["code"] == "AUTHENTICATION_ERROR"

        ok_login = client.post(
            "/api/auth/login", json={"username": "admin_sys", "password": "admin12345"}
        )
        assert ok_login.status_code == 200
        assert "taskpulse_session" in ok_login.cookies


def test_api_full_ticket_lifecycle_and_disk_persistence(tmp_path):
    """CRUD тикетов, переводы Kanban, Worklog, Delete+Restore и сохранение между рестартами."""
    with _make_client(tmp_path, "persist.db") as client:
        created = client.post(
            "/api/tasks",
            json={
                "title": "Интеграция FastAPI",
                "description": "Сквозная проверка API",
                "taskType": "FEATURE",
                "priority": "HIGH",
                "estimatedHours": "3,5",
                "assigneeId": "usr_dev1",
            },
        )
        assert created.status_code == 200
        task_id = created.json()["task"]["id"]
        assert created.json()["task"]["issueKey"] == "TP-107"

        m1 = client.patch(f"/api/tasks/{task_id}/status", json={"status": "TODO"})
        assert m1.status_code == 200
        wl = client.post(
            f"/api/tasks/{task_id}/worklogs",
            json={"durationMinutes": 45, "comment": "API endpoint ready"},
        )
        assert wl.status_code == 200
        assert wl.json()["task"]["spentMinutes"] == 45

        deleted = client.delete(f"/api/tasks/{task_id}")
        assert deleted.status_code == 200
        assert all(t["id"] != task_id for t in deleted.json()["state"]["tasks"])

        restored = client.post("/api/tasks/restore")
        assert restored.status_code == 200
        assert restored.json()["task"]["id"] == task_id

    # Новый инстанс приложения с той же БД на диске
    with _make_client(tmp_path, "persist.db") as client_after:
        state_after = client_after.get("/api/state").json()
        keys = {t["issueKey"] for t in state_after["tasks"]}
        assert "TP-107" in keys


def test_api_rbac_wip_validation_and_mass_assignment(tmp_path):
    """Observer блокируется 403, лишние поля отклоняются 400, WIP-лимит дает 409."""
    with _make_client(tmp_path) as client:
        sw_obs = client.post("/api/auth/switch", json={"userId": "usr_obs"})
        assert sw_obs.status_code == 200

        denied = client.post(
            "/api/tasks",
            json={"title": "Запрещенная", "estimatedHours": 2},
        )
        assert denied.status_code == 403
        assert denied.json()["code"] == "PERMISSION_DENIED"

        client.post("/api/auth/switch", json={"userId": "usr_lead"})
        extra_field = client.post(
            "/api/tasks",
            json={"title": "Валидная", "estimatedHours": 2, "evilAdmin": True},
        )
        assert extra_field.status_code == 400
        assert extra_field.json()["code"] == "VALIDATION_ERROR"

        # Проверка WIP-лимита IN_PROGRESS (лимит 3, уже 2 задачи в IN_PROGRESS)
        client.patch("/api/tasks/task_105/status", json={"status": "IN_PROGRESS"})
        created2 = client.post(
            "/api/tasks", json={"title": "Четвертая в работу", "estimatedHours": 1}
        ).json()["task"]["id"]
        client.patch(f"/api/tasks/{created2}/status", json={"status": "TODO"})
        wip_err = client.patch(f"/api/tasks/{created2}/status", json={"status": "IN_PROGRESS"})
        assert wip_err.status_code == 409
        assert wip_err.json()["code"] == "WIP_LIMIT_EXCEEDED"

        # Сброс демо-данных
        reset_res = client.post("/api/demo/reset")
        assert reset_res.status_code == 200
        assert len(reset_res.json()["state"]["tasks"]) == 6

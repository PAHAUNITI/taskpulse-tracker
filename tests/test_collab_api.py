"""
Интеграционные тесты командной платформы TaskPulse:
независимые cookie-сессии, регистрация в production (--no-seed), роли, спринты,
взятие задачи (claim), комментарии, общий и личные чаты (IDOR) и личные заметки.
"""

from fastapi.testclient import TestClient

from config.settings import AppConfig
from src.server.app import create_web_app


def _make_prod_app(tmp_path, db_name: str = "prod.db"):
    cfg = AppConfig(
        environment="production",
        database_url=f"sqlite:///{tmp_path / db_name}",
        upload_dir=str(tmp_path / "uploads"),
        log_file=str(tmp_path / "prod.log"),
        password_salt_rounds=1000,
        seed_demo=False,
        allow_demo_switch=False,
        public_register=True,
    )
    return create_web_app(config=cfg)


def test_production_first_user_admin_isolated_cookies_and_restart_session(tmp_path):
    """Первый юзер -> ADMIN; сессии двух клиентов изолированы и переживают рестарт."""
    app = _make_prod_app(tmp_path)
    with TestClient(app) as guest, TestClient(app) as admin_c, TestClient(app) as dev_c:
        assert guest.get("/api/state").status_code == 401
        me_guest = guest.get("/api/auth/me").json()
        assert me_guest["authenticated"] is False
        assert me_guest["features"]["allowDemoSwitch"] is False

        # Первый пользователь автоматически получает ADMINISTRATOR
        r1 = admin_c.post(
            "/api/auth/register",
            json={
                "username": "boss_admin",
                "fullName": "Главный Админ",
                "email": "boss@corp.ru",
                "password": "Password123!",
                "consentPd": True,
            },
        )
        assert r1.status_code == 200
        assert r1.json()["user"]["role"] == "ADMINISTRATOR"

        # Второй пользователь получает DEVELOPER
        r2 = dev_c.post(
            "/api/auth/register",
            json={
                "username": "oleg_dev",
                "fullName": "Олег Разработчик",
                "email": "oleg@corp.ru",
                "password": "Password123!",
                "consentPd": True,
            },
        )
        assert r2.status_code == 200
        assert r2.json()["user"]["role"] == "DEVELOPER"

        # Изоляция сессий: каждый клиент видит свой currentUserId
        assert admin_c.get("/api/state").json()["currentUserId"] == r1.json()["user"]["id"]
        assert dev_c.get("/api/state").json()["currentUserId"] == r2.json()["user"]["id"]
        assert guest.get("/api/state").status_code == 401

        saved_cookie = dev_c.cookies.get("taskpulse_session")
        assert saved_cookie

    # Рестарт сервера поверх той же БД: кука dev_c по-прежнему авторизует пользователя!
    app2 = _make_prod_app(tmp_path)
    with TestClient(app2) as dev_after_restart:
        dev_after_restart.cookies.set("taskpulse_session", saved_cookie)
        me_after = dev_after_restart.get("/api/auth/me").json()
        assert me_after["authenticated"] is True
        assert me_after["user"]["username"] == "oleg_dev"


def test_sprints_claim_comments_dm_idor_and_personal_notes(tmp_path):
    """Спринты, взятие задачи, комментарии, приватность ЛС (IDOR) и личных заметок."""
    app = _make_prod_app(tmp_path, "collab.db")
    with TestClient(app) as c_lead, TestClient(app) as c_dev1, TestClient(app) as c_dev2:
        u_lead = c_lead.post(
            "/api/auth/register",
            json={"username": "lead", "email": "lead@c.ru", "password": "Pass123!"},
        ).json()["user"]
        u_dev1 = c_dev1.post(
            "/api/auth/register",
            json={"username": "dev1", "email": "dev1@c.ru", "password": "Pass123!"},
        ).json()["user"]
        c_dev2.post(
            "/api/auth/register",
            json={"username": "dev2", "email": "dev2@c.ru", "password": "Pass123!"},
        )

        # Создание и активация нового спринта
        spr = c_lead.post(
            "/api/sprints",
            json={"name": "Sprint VPS", "goal": "Деплой на Linux", "activate": True},
        )
        assert spr.status_code == 200
        sprint_id = spr.json()["sprint"]["id"]
        assert spr.json()["state"]["sprintName"] == "Sprint VPS"

        # Создание свободной задачи -> dev1 берет себе -> dev2 не может перехватить
        task = c_lead.post(
            "/api/tasks",
            json={"title": "Настроить Nginx и WS", "estimatedHours": 3, "sprintId": sprint_id},
        ).json()["task"]
        claim_ok = c_dev1.post(f"/api/tasks/{task['id']}/claim")
        assert claim_ok.status_code == 200
        assert claim_ok.json()["task"]["assigneeId"] == u_dev1["id"]

        claim_stolen = c_dev2.post(f"/api/tasks/{task['id']}/claim")
        assert claim_stolen.status_code == 403

        # Комментарии: dev1 пишет, dev2 не может удалить чужой комментарий, lead может
        cmt = c_dev1.post(
            f"/api/tasks/{task['id']}/comments", json={"body": "Нужен порт 8000 в Nginx"}
        )
        assert cmt.status_code == 200
        cid = cmt.json()["comment"]["id"]
        assert c_dev2.delete(f"/api/tasks/{task['id']}/comments/{cid}").status_code == 403
        assert c_lead.delete(f"/api/tasks/{task['id']}/comments/{cid}").status_code == 200

        # Чаты: общий канал и личный диалог (IDOR-защита от dev2)
        gen = c_lead.post(
            "/api/chats/messages", json={"channel": "general", "body": "Всем доброе утро"}
        )
        assert gen.status_code == 200
        dm = c_lead.post(
            "/api/chats/messages",
            json={"recipientId": u_dev1["id"], "body": "Секретная правка для dev1"},
        )
        assert dm.status_code == 200
        dm_channel = dm.json()["channel"]
        assert dm_channel.startswith("dm:")

        read_by_dev1 = c_dev1.get(f"/api/chats/messages?channel={dm_channel}")
        assert read_by_dev1.status_code == 200
        assert read_by_dev1.json()["messages"][0]["body"] == "Секретная правка для dev1"

        read_idor = c_dev2.get(f"/api/chats/messages?channel={dm_channel}")
        assert read_idor.status_code == 403
        assert read_idor.json()["code"] == "PERMISSION_DENIED"

        # Личные заметки изолированы по пользователю
        note = c_dev1.post(
            "/api/notes", json={"title": "Памятка dev1", "content": "SSH ключ обновлен"}
        )
        assert note.status_code == 200
        nid = note.json()["note"]["id"]
        assert len(c_dev1.get("/api/notes").json()["notes"]) == 1
        assert len(c_dev2.get("/api/notes").json()["notes"]) == 0
        assert c_dev2.post(
            "/api/notes", json={"id": nid, "title": "Взлом", "content": "hack"}
        ).status_code == 403

        # Повышение роли dev1 -> TEAM_LEAD администратором и запрет TEAM_LEAD -> ADMIN
        up_tl = c_lead.patch(f"/api/auth/users/{u_dev1['id']}/role", json={"role": "TEAM_LEAD"})
        assert up_tl.status_code == 200
        assert up_tl.json()["user"]["role"] == "TEAM_LEAD"
        deny_adm = c_dev1.patch(
            f"/api/auth/users/{u_lead['id']}/role", json={"role": "DEVELOPER"}
        )
        assert deny_adm.status_code == 403

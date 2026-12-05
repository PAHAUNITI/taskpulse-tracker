"""
Генератор UML диаграмм комплекса «TaskPulse» (обновлено на День 7).
Включает иерархию исключений DomainError, слой валидации и систему логирования:
1. Class Diagram (доменные классы + иерархия исключений + валидаторы)
2. Component Diagram (подсистемы + Validation & Exception/Logging Core)
3. Deployment Diagram
4. Activity Diagram (с ветвлением обработки ошибок и записью в application.log)
5. State Machine Diagram
6. Communication Diagram (с обработкой исключений и логированием)
"""

import os
from PIL import Image, ImageDraw, ImageFont


def get_fonts():
    try:
        font_title = ImageFont.truetype("arialbd.ttf", 26)
        font_sub = ImageFont.truetype("arialbd.ttf", 18)
        font_box = ImageFont.truetype("arialbd.ttf", 14)
        font_text = ImageFont.truetype("arial.ttf", 12)
        font_text_bold = ImageFont.truetype("arialbd.ttf", 12)
        font_mono = ImageFont.truetype("consola.ttf", 11)
        font_rel = ImageFont.truetype("ariali.ttf", 11)
    except Exception:
        font_title = ImageFont.load_default()
        font_sub = font_title
        font_box = font_title
        font_text = font_title
        font_text_bold = font_title
        font_mono = font_title
        font_rel = font_title
    return font_title, font_sub, font_box, font_text, font_text_bold, font_mono, font_rel


def _draw_inheritance_triangle(draw, tip_x: int, tip_y: int, color: str = "#B91C1C") -> None:
    """Рисует полый треугольник UML Generalization вершиной вверх в (tip_x, tip_y)."""
    draw.polygon(
        [(tip_x, tip_y), (tip_x - 8, tip_y + 14), (tip_x + 8, tip_y + 14)],
        fill="#FFFFFF",
        outline=color,
    )


def draw_class_diagram(output_path):
    w, h = 1920, 1460
    img = Image.new("RGB", (w, h), "#F8FAFC")
    draw = ImageDraw.Draw(img)
    f_title, f_sub, f_box, f_text, f_bold, f_mono, f_rel = get_fonts()

    draw.text((w // 2, 35), "UML Диаграмма классов (Class Diagram) — Версия Дня 7", fill="#0F172A", font=f_title, anchor="mm")
    draw.text((w // 2, 70), "Доменные сущности, валидаторы, фасад TaskPulseApp и иерархия исключений DomainError", fill="#475569", font=f_sub, anchor="mm")

    classes = [
        {
            "name": "User", "stereo": "«entity»", "x": 100, "y": 140, "w": 280, "h": 260,
            "attrs": ["- id: UUID", "- username: String [3..50]", "- email: String", "- passwordHash: String", "- role: UserRole"],
            "methods": ["+ authenticate(pwd): AuthSession", "+ verifyRole(roles): Void"]
        },
        {
            "name": "Project", "stereo": "«aggregate root»", "x": 480, "y": 140, "w": 300, "h": 240,
            "attrs": ["- id: UUID", "- name: String", "- key: String [TP]", "- ownerId: UUID", "- createdAt: DateTime"],
            "methods": ["+ createSprint(goal): Sprint", "+ addTask(task): Task", "+ getBacklog(): Task[*]"]
        },
        {
            "name": "Sprint", "stereo": "«entity»", "x": 900, "y": 140, "w": 290, "h": 260,
            "attrs": ["- id: UUID", "- projectId: UUID", "- name: String", "- goal: String", "- status: SprintStatus", "- capacityHours: Float"],
            "methods": ["+ startSprint(): Void", "+ finishSprint(): Void", "+ calculateBurndown(): Dict"]
        },
        {
            "name": "Task", "stereo": "«entity»", "x": 480, "y": 490, "w": 320, "h": 310,
            "attrs": ["- id: UUID", "- issueKey: String", "- projectId: UUID", "- title: String [3..200]", "- description: String", "- status: TaskStatus", "- priority: TaskPriority", "- estimatedMin: Int", "- spentMin: Int", "- remainingMin: Int"],
            "methods": ["+ transitionStatus(status): Task", "+ logWork(min, comment): Worklog", "+ assignTo(userId): Task"]
        },
        {
            "name": "Worklog", "stereo": "«entity»", "x": 100, "y": 530, "w": 280, "h": 220,
            "attrs": ["- id: UUID", "- taskId: UUID", "- userId: UUID", "- durationMin: Int [1..1440]", "- comment: String [<=500]", "- loggedAt: DateTime"],
            "methods": ["+ validateDuration(): Bool"]
        },
        {
            "name": "GitCommit", "stereo": "«value object»", "x": 900, "y": 530, "w": 290, "h": 220,
            "attrs": ["- sha: String [40]", "- taskId: UUID", "- branch: String", "- message: String", "- authorName: String"],
            "methods": ["+ extractIssueKey(): String", "+ isClosingDirective(): Bool"]
        },
        {
            "name": "TaskPulseApp / Validators", "stereo": "«facade & boundary»", "x": 1320, "y": 180, "w": 460, "h": 310,
            "attrs": ["- config: AppConfig", "- authService: AuthService", "- taskService: TaskService", "- timeService: TimeTrackingService"],
            "methods": ["+ login(user, pwd): AuthSession", "+ createTicket(...): Task", "+ assignTicket(taskId, userId): Task", "+ validate_number_range(...)", "+ validate_email_address(email): Str", "+ shutdown(): Void  [finally]"]
        }
    ]

    for c in classes:
        x, y, cw, ch = c["x"], c["y"], c["w"], c["h"]
        draw.rectangle([x, y, x + cw, y + ch], fill="#FFFFFF", outline="#0284C7", width=2)
        draw.rectangle([x, y, x + cw, y + 42], fill="#0284C7", outline="#0284C7")
        draw.text((x + cw // 2, y + 12), c["stereo"], fill="#BAE6FD", font=f_rel, anchor="mm")
        draw.text((x + cw // 2, y + 28), c["name"], fill="#FFFFFF", font=f_box, anchor="mm")

        ay = y + 48
        for attr in c["attrs"]:
            draw.text((x + 8, ay), attr, fill="#1E293B", font=f_mono)
            ay += 18
        draw.line([x, ay + 4, x + cw, ay + 4], fill="#CBD5E1", width=1)
        my = ay + 10
        for method in c["methods"]:
            draw.text((x + 8, my), method, fill="#0369A1", font=f_mono)
            my += 18

    # Связи доменных классов
    draw.line([630, 380, 630, 490], fill="#0F172A", width=2)
    draw.polygon([(630, 380), (624, 395), (630, 410), (636, 395)], fill="#0F172A")
    draw.text((645, 415), "1", fill="#0F172A", font=f_bold)
    draw.text((645, 468), "0..*", fill="#0F172A", font=f_bold)

    draw.line([780, 240, 900, 240], fill="#0F172A", width=2)
    draw.polygon([(780, 240), (795, 234), (810, 240), (795, 246)], fill="#FFFFFF", outline="#0F172A")
    draw.text((818, 222), "1", fill="#0F172A", font=f_bold)
    draw.text((880, 222), "0..*", fill="#0F172A", font=f_bold)

    draw.line([480, 640, 380, 640], fill="#0F172A", width=2)
    draw.polygon([(480, 640), (465, 634), (450, 640), (465, 646)], fill="#0F172A")
    draw.text((440, 622), "1", fill="#0F172A", font=f_bold)
    draw.text((395, 622), "0..*", fill="#0F172A", font=f_bold)

    draw.line([800, 640, 900, 640], fill="#0F172A", width=2)
    draw.text((815, 622), "1", fill="#0F172A", font=f_bold)
    draw.text((880, 622), "0..*", fill="#0F172A", font=f_bold)

    draw.line([240, 400, 240, 470, 480, 530], fill="#64748B", width=2)
    draw.text((295, 482), "«assigned to»", fill="#64748B", font=f_rel)

    draw.line([1320, 340, 800, 530], fill="#0284C7", width=2)
    draw.text((1040, 445), "«orchestrates & validates»", fill="#0284C7", font=f_rel)

    # ===== Секция Дня 7: Иерархия пользовательских исключений =====
    draw.rounded_rectangle([60, 845, 1850, 1425], radius=12, fill="#FFF1F2", outline="#E11D48", width=2)
    draw.text((90, 870), "Иерархия пользовательских классов исключений (src/domain/exceptions.py — День 7)", fill="#9F1239", font=f_sub)

    # Корневой класс DomainError
    dx, dy, dw, dh = 740, 905, 420, 115
    draw.rectangle([dx, dy, dx + dw, dy + dh], fill="#FFFFFF", outline="#9F1239", width=3)
    draw.rectangle([dx, dy, dx + dw, dy + 34], fill="#9F1239")
    draw.text((dx + dw // 2, dy + 17), "«exception» DomainError(Exception)", fill="#FFFFFF", font=f_box, anchor="mm")
    draw.text((dx + 12, dy + 44), "+ message: str | + error_code: str", fill="#1E293B", font=f_mono)
    draw.text((dx + 12, dy + 64), "+ user_message: str  (безопасный вывод)", fill="#059669", font=f_mono)
    draw.text((dx + 12, dy + 84), "+ details: Dict[str, Any]  (в журнал лога)", fill="#475569", font=f_mono)

    # Наследники первого уровня (6 классов)
    lvl1 = [
        {"name": "ValidationError", "code": "VALIDATION_ERROR", "x": 85},
        {"name": "NotFoundError", "code": "NOT_FOUND", "x": 370},
        {"name": "AuthenticationError", "code": "AUTHENTICATION_ERROR", "x": 655},
        {"name": "PermissionDeniedError", "code": "PERMISSION_DENIED", "x": 940},
        {"name": "BusinessRuleError", "code": "BUSINESS_RULE", "x": 1225},
        {"name": "StorageError", "code": "STORAGE_ERROR", "x": 1510},
    ]

    bus_y = 1065
    draw.line([210, bus_y, 1635, bus_y], fill="#B91C1C", width=2)
    draw.line([dx + dw // 2, dy + dh + 14, dx + dw // 2, bus_y], fill="#B91C1C", width=2)
    _draw_inheritance_triangle(draw, dx + dw // 2, dy + dh)

    for item in lvl1:
        bx, by, bw, bh = item["x"], 1100, 250, 72
        cx = bx + bw // 2
        draw.line([cx, bus_y, cx, by], fill="#B91C1C", width=2)
        draw.rectangle([bx, by, bx + bw, by + bh], fill="#FFFFFF", outline="#DC2626", width=2)
        draw.rectangle([bx, by, bx + bw, by + 26], fill="#DC2626")
        draw.text((cx, by + 13), item["name"], fill="#FFFFFF", font=f_bold, anchor="mm")
        draw.text((cx, by + 48), f"code: {item['code']}", fill="#475569", font=f_mono, anchor="mm")

    # Наследники BusinessRuleError (3 класса)
    biz_cx = 1225 + 125
    sub_bus_y = 1225
    draw.line([biz_cx, 1172 + 14, biz_cx, sub_bus_y], fill="#B91C1C", width=2)
    _draw_inheritance_triangle(draw, biz_cx, 1172)
    draw.line([1010, sub_bus_y, 1670, sub_bus_y], fill="#B91C1C", width=2)

    lvl2 = [
        {"name": "WipLimitExceededError", "desc": "Превышен WIP лимит", "x": 870},
        {"name": "InvalidStatusTransitionError", "desc": "Запрещенный переход", "x": 1200},
        {"name": "ConflictError", "desc": "Дубликат / DONE задача", "x": 1530},
    ]
    for sub in lvl2:
        sx, sy, sw, sh = sub["x"], 1265, 280, 72
        scx = sx + sw // 2
        draw.line([scx, sub_bus_y, scx, sy], fill="#B91C1C", width=2)
        draw.rectangle([sx, sy, sx + sw, sy + sh], fill="#FFFFFF", outline="#EA580C", width=2)
        draw.rectangle([sx, sy, sx + sw, sy + 26], fill="#EA580C")
        draw.text((scx, sy + 13), sub["name"], fill="#FFFFFF", font=f_bold, anchor="mm")
        draw.text((scx, sy + 48), sub["desc"], fill="#475569", font=f_mono, anchor="mm")

    # Пунктирная связь «throws» от Task/Facade к DomainError
    draw.line([1550, 490, 1550, 845], fill="#9F1239", width=2)
    draw.text((1565, 680), "«throws & handles»", fill="#9F1239", font=f_rel)

    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    img.save(output_path, "PNG", dpi=(300, 300))
    print(f"Updated Class diagram saved: {output_path}")


def draw_component_diagram(output_path):
    w, h = 1820, 1140
    img = Image.new("RGB", (w, h), "#F8FAFC")
    draw = ImageDraw.Draw(img)
    f_title, f_sub, f_box, f_text, f_bold, f_mono, f_rel = get_fonts()

    draw.text((w // 2, 35), "UML Диаграмма компонентов (Component Diagram) — Версия Дня 7", fill="#0F172A", font=f_title, anchor="mm")
    draw.text((w // 2, 70), "Логическая организация подсистем с учетом Validation Engine и Exception/Logging Core", fill="#475569", font=f_sub, anchor="mm")

    components = [
        {"id": "ui", "name": "«component»\nCLI Entry Point / Web UI\n(main.py + React)", "x": 100, "y": 310, "w": 270, "h": 140, "color": "#0284C7"},
        {"id": "gw", "name": "«component»\nFacade & Auth Gateway\n(TaskPulseApp + Auth)", "x": 470, "y": 310, "w": 270, "h": 140, "color": "#E11D48"},
        {"id": "task_srv", "name": "«component»\nTask & Sprint Service", "x": 860, "y": 170, "w": 280, "h": 140, "color": "#2563EB"},
        {"id": "time_srv", "name": "«component»\nTime Tracking Service", "x": 860, "y": 450, "w": 280, "h": 140, "color": "#059669"},
        {"id": "val_core", "name": "«component»\nValidation & Exception Core\n(validators.py, exceptions.py)", "x": 860, "y": 720, "w": 310, "h": 130, "color": "#D97706"},
        {"id": "log_core", "name": "«component»\nLogging & Masking Engine\n(logger.py -> application.log)", "x": 1270, "y": 720, "w": 310, "h": 130, "color": "#0F766E"},
        {"id": "git_hook", "name": "«component»\nGit Webhook Consumer", "x": 470, "y": 720, "w": 270, "h": 130, "color": "#475569"},
        {"id": "db_acc", "name": "«component»\nData Access Layer\n(Repository / ORM)", "x": 1270, "y": 310, "w": 270, "h": 140, "color": "#7C3AED"},
        {"id": "ext_git", "name": "«external»\nGitHub / GitLab API", "x": 100, "y": 730, "w": 240, "h": 110, "color": "#334155"},
    ]

    for c in components:
        x, y, cw, ch = c["x"], c["y"], c["w"], c["h"]
        draw.rectangle([x, y, x + cw, y + ch], fill="#FFFFFF", outline=c["color"], width=2)
        draw.rectangle([x + cw - 32, y + 8, x + cw - 8, y + 26], fill="#F1F5F9", outline=c["color"], width=1)
        draw.rectangle([x + cw - 36, y + 11, x + cw - 28, y + 16], fill="#FFFFFF", outline=c["color"], width=1)
        draw.rectangle([x + cw - 36, y + 18, x + cw - 28, y + 23], fill="#FFFFFF", outline=c["color"], width=1)
        draw.text((x + cw // 2, y + ch // 2), c["name"], fill="#0F172A", font=f_box, anchor="mm", align="center")

    def draw_lolipop(x, y, name):
        r = 8
        draw.ellipse([x - r, y - r, x + r, y + r], fill="#FFFFFF", outline="#0284C7", width=2)
        draw.text((x, y - 16), name, fill="#0284C7", font=f_mono, anchor="mm")

    draw.line([370, 380, 420, 380], fill="#0284C7", width=2)
    draw_lolipop(420, 380, "IFacadeApi")
    draw.line([428, 380, 470, 380], fill="#0284C7", width=2)

    draw.line([740, 350, 800, 240], fill="#2563EB", width=2)
    draw_lolipop(800, 240, "ITaskApi")
    draw.line([808, 240, 860, 240], fill="#2563EB", width=2)

    draw.line([740, 410, 800, 520], fill="#059669", width=2)
    draw_lolipop(800, 520, "ITimeApi")
    draw.line([808, 520, 860, 520], fill="#059669", width=2)

    draw.line([340, 785, 405, 785], fill="#475569", width=2)
    draw_lolipop(405, 785, "IWebhook")
    draw.line([413, 785, 470, 785], fill="#475569", width=2)

    # Связь Validation & Logging с сервисами и фасадом
    draw.line([1000, 590, 1000, 720], fill="#D97706", width=2)
    draw.text((1005, 650), "IValidate / DomainError", fill="#B45309", font=f_mono)

    draw.line([1170, 785, 1270, 785], fill="#0F766E", width=2)
    draw.text((1220, 765), "ILogEvent", fill="#0F766E", font=f_mono, anchor="mm")

    draw.line([605, 450, 860, 760], fill="#D97706", width=2)
    draw.text((665, 610), "«catches & masks»", fill="#B45309", font=f_rel)

    draw.line([1140, 240, 1205, 340], fill="#7C3AED", width=2)
    draw_lolipop(1205, 340, "IDataAccess")
    draw.line([1213, 340, 1270, 340], fill="#7C3AED", width=2)

    draw.line([1140, 520, 1205, 410], fill="#7C3AED", width=2)
    draw_lolipop(1205, 410, "IDataAccess")
    draw.line([1213, 410, 1270, 410], fill="#7C3AED", width=2)

    draw.rectangle([1600, 310, 1770, 440], fill="#F1F5F9", outline="#0F172A", width=2)
    draw.text((1685, 375), "PostgreSQL 16\n/ In-Memory Store", fill="#0F172A", font=f_bold, anchor="mm", align="center")
    draw.line([1540, 380, 1600, 380], fill="#0F172A", width=2)

    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    img.save(output_path, "PNG", dpi=(300, 300))
    print(f"Updated Component diagram saved: {output_path}")


def draw_deployment_diagram(output_path):
    w, h = 1800, 1100
    img = Image.new("RGB", (w, h), "#F8FAFC")
    draw = ImageDraw.Draw(img)
    f_title, f_sub, f_box, f_text, f_bold, f_mono, f_rel = get_fonts()

    draw.text((w // 2, 35), "UML Диаграмма развёртывания (Deployment Diagram)", fill="#0F172A", font=f_title, anchor="mm")
    draw.text((w // 2, 70), "Физическая инфраструктура, контейнеризация Docker и сетевые протоколы «TaskPulse»", fill="#475569", font=f_sub, anchor="mm")

    def draw_3d_node(x, y, nw, nh, depth=20, fill="#FFFFFF", outline="#0284C7", title="«device»"):
        draw.rectangle([x, y + depth, x + nw - depth, y + nh], fill=fill, outline=outline, width=2)
        draw.polygon([(x, y + depth), (x + depth, y), (x + nw, y), (x + nw - depth, y + depth)], fill="#E2E8F0", outline=outline)
        draw.polygon([(x + nw - depth, y + depth), (x + nw, y), (x + nw, y + nh - depth), (x + nw - depth, y + nh)], fill="#CBD5E1", outline=outline)
        draw.text((x + (nw - depth) // 2, y + depth + 18), title, fill="#0F172A", font=f_bold, anchor="mm")

    draw_3d_node(100, 260, 420, 480, title="«device: Workstation»\nClient PC / Browser")
    draw.rectangle([140, 360, 440, 520], fill="#EFF6FF", outline="#2563EB", width=2)
    draw.text((290, 390), "«execution environment»\nChromium / Firefox Browser", fill="#1E3A8A", font=f_bold, anchor="mm", align="center")
    draw.rectangle([160, 430, 420, 490], fill="#FFFFFF", outline="#2563EB")
    draw.text((290, 460), "«artifact»\nTaskPulse Web SPA / CLI", fill="#0F172A", font=f_mono, anchor="mm", align="center")

    draw_3d_node(640, 180, 540, 680, title="«device: App Server Host»\nLinux / Docker Engine Node")
    draw.rectangle([680, 280, 1100, 460], fill="#F0FDF4", outline="#16A34A", width=2)
    draw.text((890, 305), "«container: Docker»\nTaskPulse App Server (Port 3000)", fill="#166534", font=f_bold, anchor="mm", align="center")
    draw.rectangle([700, 340, 1080, 440], fill="#FFFFFF", outline="#16A34A")
    draw.text((890, 390), "«artifact»\nTaskPulseApp Facade + Validators\n(Python 3.12 + application.log)", fill="#0F172A", font=f_mono, anchor="mm", align="center")

    draw.rectangle([680, 500, 1100, 640], fill="#FFF7ED", outline="#EA580C", width=2)
    draw.text((890, 525), "«container: Docker»\nAsync Worker & Burndown Engine", fill="#9A3412", font=f_bold, anchor="mm", align="center")
    draw.rectangle([700, 560, 1080, 620], fill="#FFFFFF", outline="#EA580C")
    draw.text((890, 590), "«artifact»\nAnalytics Calculator Service", fill="#0F172A", font=f_mono, anchor="mm")

    draw_3d_node(1300, 260, 420, 480, title="«device: Database Server»\nDedicated Storage Node")
    draw.rectangle([1340, 360, 1640, 540], fill="#FAF5FF", outline="#7C3AED", width=2)
    draw.text((1490, 390), "«container: Docker»\nPostgreSQL 16 Alpine", fill="#5B21B6", font=f_bold, anchor="mm", align="center")
    draw.rectangle([1360, 430, 1620, 510], fill="#FFFFFF", outline="#7C3AED")
    draw.text((1490, 470), "«artifact / database»\ntaskpulse_db (ACID Data)", fill="#0F172A", font=f_mono, anchor="mm", align="center")

    draw.line([500, 440, 680, 390], fill="#2563EB", width=3)
    draw.text((590, 395), "HTTPS / WSS (443)\nTLS 1.3 encrypted", fill="#2563EB", font=f_mono, anchor="mm", align="center")
    draw.line([1100, 390, 1340, 440], fill="#7C3AED", width=3)
    draw.text((1220, 395), "TCP / IP (5432)\nInternal Docker Network", fill="#7C3AED", font=f_mono, anchor="mm", align="center")

    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    img.save(output_path, "PNG", dpi=(300, 300))
    print(f"Deployment diagram saved: {output_path}")


def draw_activity_diagram(output_path):
    w, h = 1820, 1280
    img = Image.new("RGB", (w, h), "#F8FAFC")
    draw = ImageDraw.Draw(img)
    f_title, f_sub, f_box, f_text, f_bold, f_mono, f_rel = get_fonts()

    draw.text((w // 2, 35), "UML Диаграмма деятельности (Activity Diagram) — Версия Дня 7", fill="#0F172A", font=f_title, anchor="mm")
    draw.text((w // 2, 70), "Бизнес-процесс Kanban и списания времени с валидацией, генерацией DomainError и логированием", fill="#475569", font=f_sub, anchor="mm")

    draw.rectangle([100, 110, 860, 1230], fill="#FFFFFF", outline="#CBD5E1", width=2)
    draw.rectangle([100, 110, 860, 150], fill="#E2E8F0")
    draw.text((480, 130), "Свимлейн: Пользователь / CLI", fill="#0F172A", font=f_bold, anchor="mm")

    draw.rectangle([860, 110, 1720, 1230], fill="#FFFFFF", outline="#CBD5E1", width=2)
    draw.rectangle([860, 110, 1720, 150], fill="#E2E8F0")
    draw.text((1290, 130), "Свимлейн: Фасад TaskPulseApp, Валидаторы & Логгер", fill="#0F172A", font=f_bold, anchor="mm")

    def draw_action(x, y, text, aw=290, ah=54, bg="#F0F9FF", border="#0284C7"):
        draw.rounded_rectangle([x - aw // 2, y - ah // 2, x + aw // 2, y + ah // 2], radius=14, fill=bg, outline=border, width=2)
        draw.text((x, y), text, fill="#0F172A", font=f_text, anchor="mm", align="center")

    def draw_decision(x, y, text="", size=28):
        draw.polygon([(x, y - size), (x + size, y), (x, y + size), (x - size, y)], fill="#FEF3C7", outline="#D97706", width=2)
        if text:
            draw.text((x, y - size - 14), text, fill="#B45309", font=f_mono, anchor="mm")

    draw.ellipse([480 - 14, 180 - 14, 480 + 14, 180 + 14], fill="#0F172A")
    draw.line([480, 194, 480, 225], fill="#0F172A", width=2)
    draw_action(480, 252, "1. Отправить запрос\n(перенос статуса / списание времени)")
    draw.line([625, 252, 1180, 252], fill="#0F172A", width=2)

    draw_action(1180, 252, "2. Проверка типов, диапазонов и\nбизнес-правил (validators.py)")
    draw.line([1180, 279, 1180, 340], fill="#0F172A", width=2)

    # Ветвление валидации (День 7)
    draw_decision(1180, 368, "Данные и права валидны?")

    # Нет -> Генерация исключения и логирование
    draw.line([1208, 368, 1520, 368, 1520, 413], fill="#DC2626", width=2)
    draw.text((1360, 350), "[Ошибка / Conflict]", fill="#DC2626", font=f_mono, anchor="mm")
    draw_action(1520, 440, "3a. raise DomainError\n(Validation/NotFound/Conflict)", aw=280, bg="#FFF1F2", border="#DC2626")
    draw.line([1520, 467, 1520, 520], fill="#DC2626", width=2)
    draw_action(1520, 548, "3b. Записать детали в лог\n(application.log + Masking)", aw=280, bg="#FFF1F2", border="#DC2626")
    draw.line([1380, 548, 480, 548], fill="#DC2626", width=2)
    draw_action(480, 548, "3c. Отобразить user_message\nбез раскрытия технических деталей", aw=300, bg="#FFF1F2", border="#DC2626")
    draw.line([480, 575, 480, 625], fill="#DC2626", width=2)
    draw.ellipse([480 - 16, 642 - 16, 480 + 16, 642 + 16], fill="#FFFFFF", outline="#DC2626", width=2)
    draw.ellipse([480 - 10, 642 - 10, 480 + 10, 642 + 10], fill="#DC2626")

    # Да -> Проверка WIP-лимита и исполнение
    draw.line([1180, 396, 1180, 680], fill="#059669", width=2)
    draw.text((1255, 500), "[Данные корректны]", fill="#059669", font=f_mono, anchor="mm")
    draw_action(1180, 708, "4. Проверить WIP-лимит и статус\n(TaskService / TimeTrackingService)", aw=310)
    draw.line([1180, 735, 1180, 790], fill="#0F172A", width=2)

    draw_action(1180, 818, "5. Выполнить чистую функцию\n(contracts.py -> новый объект Task)", aw=310)
    draw.line([1180, 845, 1180, 900], fill="#0F172A", width=2)

    draw_action(1180, 928, "6. Сохранить состояние (save_task)\nи записать INFO в application.log", aw=310, bg="#ECFDF5", border="#059669")
    draw.line([1180, 955, 1180, 1020], fill="#0F172A", width=2)

    draw_action(1180, 1048, "7. Вернуть результат и освободить\nресурсы в finally (close_logging)", aw=310)
    draw.line([1025, 1048, 480, 1048], fill="#059669", width=2)
    draw_action(480, 1048, "8. Показать успешный результат\nи метрики Burndown пользователю", aw=300, bg="#ECFDF5", border="#059669")
    draw.line([480, 1075, 480, 1130], fill="#0F172A", width=2)
    draw.ellipse([480 - 18, 1150 - 18, 480 + 18, 1150 + 18], fill="#FFFFFF", outline="#0F172A", width=2)
    draw.ellipse([480 - 12, 1150 - 12, 480 + 12, 1150 + 12], fill="#0F172A")

    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    img.save(output_path, "PNG", dpi=(300, 300))
    print(f"Updated Activity diagram saved: {output_path}")


def draw_state_machine_diagram(output_path):
    w, h = 1800, 900
    img = Image.new("RGB", (w, h), "#F8FAFC")
    draw = ImageDraw.Draw(img)
    f_title, f_sub, f_box, f_text, f_bold, f_mono, f_rel = get_fonts()

    draw.text((w // 2, 35), "UML Диаграмма состояний (State Machine Diagram)", fill="#0F172A", font=f_title, anchor="mm")
    draw.text((w // 2, 70), "Жизненный цикл сущности «Task» (Задача) на Kanban-доске программного комплекса «TaskPulse»", fill="#475569", font=f_sub, anchor="mm")

    states = [
        {"id": "backlog", "name": "BACKLOG\n(В бэклоге)", "x": 300, "y": 300, "w": 180, "h": 70, "color": "#64748B"},
        {"id": "todo", "name": "TO_DO\n(К выполнению)", "x": 620, "y": 300, "w": 180, "h": 70, "color": "#0284C7"},
        {"id": "in_prog", "name": "IN_PROGRESS\n(В работе)", "x": 950, "y": 300, "w": 200, "h": 70, "color": "#F59E0B"},
        {"id": "review", "name": "CODE_REVIEW\n(Код-ревью)", "x": 1280, "y": 300, "w": 200, "h": 70, "color": "#8B5CF6"},
        {"id": "done", "name": "DONE\n(Завершено)", "x": 1580, "y": 300, "w": 180, "h": 70, "color": "#10B981"},
    ]

    for s in states:
        x, y, sw, sh = s["x"], s["y"], s["w"], s["h"]
        draw.rounded_rectangle([x - sw // 2, y - sh // 2, x + sw // 2, y + sh // 2], radius=15, fill="#FFFFFF", outline=s["color"], width=3)
        draw.text((x, y), s["name"], fill="#0F172A", font=f_box, anchor="mm", align="center")

    draw.ellipse([100 - 14, 300 - 14, 100 + 14, 300 + 14], fill="#0F172A")
    draw.line([114, 300, 210, 300], fill="#0F172A", width=2)
    draw.text((160, 280), "createTask()", fill="#0F172A", font=f_mono, anchor="mm")

    transitions = [
        (390, 530, "addToSprint()", 460),
        (710, 850, "startWork() [wip_ok]", 780),
        (1050, 1180, "submitReview()", 1115),
        (1380, 1490, "approve()", 1435),
    ]
    for x1, x2, label, lx in transitions:
        draw.line([x1, 300, x2, 300], fill="#0F172A", width=2)
        draw.polygon([(x2, 300), (x2 - 15, 294), (x2 - 15, 306)], fill="#0F172A")
        draw.text((lx, 280), label, fill="#0F172A", font=f_mono, anchor="mm")

    draw.line([1670, 300, 1720, 300], fill="#0F172A", width=2)
    draw.ellipse([1740 - 18, 300 - 18, 1740 + 18, 300 + 18], fill="#FFFFFF", outline="#0F172A", width=2)
    draw.ellipse([1740 - 12, 300 - 12, 1740 + 12, 300 + 12], fill="#0F172A")

    draw.arc([950, 335, 1280, 470], start=0, end=180, fill="#E11D48", width=2)
    draw.polygon([(950, 402), (965, 396), (965, 408)], fill="#E11D48")
    draw.text((1115, 440), "requestChanges() [defect_found]", fill="#E11D48", font=f_mono, anchor="mm")

    draw.arc([950, 335, 1580, 600], start=0, end=180, fill="#DC2626", width=2)
    draw.polygon([(950, 467), (965, 461), (965, 473)], fill="#DC2626")
    draw.text((1265, 560), "reopenTask() [bug_reported]", fill="#DC2626", font=f_mono, anchor="mm")

    draw.arc([620, 335, 950, 430], start=0, end=180, fill="#64748B", width=2)
    draw.polygon([(620, 382), (635, 376), (635, 388)], fill="#64748B")
    draw.text((785, 410), "blockTask()", fill="#64748B", font=f_mono, anchor="mm")

    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    img.save(output_path, "PNG", dpi=(300, 300))
    print(f"State Machine diagram saved: {output_path}")


def draw_communication_diagram(output_path):
    w, h = 1820, 1020
    img = Image.new("RGB", (w, h), "#F8FAFC")
    draw = ImageDraw.Draw(img)
    f_title, f_sub, f_box, f_text, f_bold, f_mono, f_rel = get_fonts()

    draw.text((w // 2, 35), "UML Диаграмма кооперации (Communication Diagram) — Версия Дня 7", fill="#0F172A", font=f_title, anchor="mm")
    draw.text((w // 2, 70), "Взаимодействие CLI, Фасада, Валидаторов, Сервисов и Логгера при обработке исключений", fill="#475569", font=f_sub, anchor="mm")

    objects = [
        {"id": "cli", "name": ":CLIEntryPoint\n(main.py)", "x": 200, "y": 420, "w": 240, "h": 90, "color": "#0284C7"},
        {"id": "app", "name": ":TaskPulseApp\n(Facade & Auth)", "x": 680, "y": 240, "w": 260, "h": 90, "color": "#E11D48"},
        {"id": "task_svc", "name": ":TaskService\n(Validators & Domain)", "x": 1340, "y": 240, "w": 280, "h": 90, "color": "#2563EB"},
        {"id": "time_svc", "name": ":TimeTrackingService\n(Worklog & Conflict)", "x": 1340, "y": 640, "w": 280, "h": 90, "color": "#059669"},
        {"id": "logger", "name": ":Logger & MaskingFilter\n(application.log)", "x": 680, "y": 640, "w": 280, "h": 90, "color": "#0F766E"},
    ]

    for o in objects:
        x, y, ow, oh = o["x"], o["y"], o["w"], o["h"]
        draw.rectangle([x - ow // 2, y - oh // 2, x + ow // 2, y + oh // 2], fill="#FFFFFF", outline=o["color"], width=2)
        draw.rectangle([x - ow // 2, y - oh // 2, x + ow // 2, y - oh // 2 + 28], fill=o["color"])
        draw.text((x, y - oh // 2 + 14), o["name"].split("\n")[0], fill="#FFFFFF", font=f_bold, anchor="mm")
        draw.text((x, y + 14), o["name"].split("\n")[1], fill="#0F172A", font=f_mono, anchor="mm")

    # 1. CLI -> App
    draw.line([320, 390, 550, 265], fill="#0F172A", width=2)
    draw.text((290, 260), "1: move_ticket / log_spent_time ->", fill="#0F172A", font=f_mono)

    # 2. App -> TaskService
    draw.line([810, 240, 1200, 240], fill="#2563EB", width=2)
    draw.text((1005, 215), "2: find_task / validate ->", fill="#2563EB", font=f_mono, anchor="mm")
    draw.text((1005, 265), "<- 2.1: raise NotFoundError / ValidationError", fill="#DC2626", font=f_mono, anchor="mm")

    # 3. TaskService -> TimeTracking
    draw.line([1340, 285, 1340, 595], fill="#059669", width=2)
    draw.text((1355, 420), "3: save_task(updated) ->\n3.1: check status != DONE\n[else raise ConflictError]", fill="#059669", font=f_mono)

    # 4. App / TimeTracking -> Logger
    draw.line([680, 285, 680, 595], fill="#0F766E", width=2)
    draw.text((692, 430), "4: logger.error / warning ->\n4.1: sanitize_log_text()\n5: close_logging() [finally]", fill="#0F766E", font=f_mono)

    # 5. Logger -> File / CLI response
    draw.line([540, 640, 200, 640, 200, 465], fill="#DC2626", width=2)
    draw.text((370, 620), "<- 6: show safe err.user_message", fill="#DC2626", font=f_mono, anchor="mm")

    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    img.save(output_path, "PNG", dpi=(300, 300))
    print(f"Updated Communication diagram saved: {output_path}")


if __name__ == "__main__":
    root_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    base = os.path.join(root_dir, "docs", "diagrams")
    draw_class_diagram(os.path.join(base, "class.png"))
    draw_component_diagram(os.path.join(base, "component.png"))
    draw_deployment_diagram(os.path.join(base, "deployment.png"))
    draw_activity_diagram(os.path.join(base, "activity.png"))
    draw_state_machine_diagram(os.path.join(base, "state-machine.png"))
    draw_communication_diagram(os.path.join(base, "communication.png"))

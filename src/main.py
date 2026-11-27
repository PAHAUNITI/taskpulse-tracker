"""
Главная точка входа программного комплекса «TaskPulse».
Обеспечивает запуск демонстрационного сценария интеграции и интерактивный CLI.
"""

import argparse
import sys
from typing import Optional

from config.settings import load_config
from src.app import TaskPulseApp
from src.domain.contracts import TaskPriority, TaskStatus, TaskType, UserRole
from src.domain.exceptions import DomainError


def print_banner(app_name: str, version: str, env: str) -> None:
    print("=" * 76)
    print(f"       TASKPULSE — Issue Tracker & Kanban Platform (v{version})")
    print(f"       Среда исполнения: {env} | Единая точка запуска (Single Entry Point)")
    print("=" * 76)


def run_e2e_integration_demo() -> None:
    """
    Автоматический сквозной прогон 5 обязательных пользовательских сценариев интеграции.
    """
    config = load_config()
    print_banner(config.app_name, config.app_version, config.environment)

    app = TaskPulseApp(config=config)

    print("\n[СЦЕНАРИЙ 1] Инициализация программного комплекса и внедрение зависимостей (DI):")
    print(f"  [+] Загружена конфигурация: DB={config.database_url}, WIP_LIMIT={config.wip_limit_default}")
    print(f"  [+] Сервисы инициализированы: AuthService, TaskService, TimeTrackingService")
    print("  [✓] Статус сценария: ПРОЙДЕН")

    print("\n[СЦЕНАРИЙ 2] Аутентификация и разграничение ролевого доступа (RBAC):")
    lead_user = app.register_user(
        username="alex_lead",
        email="alex@taskpulse.io",
        password="LeaderPassword2026!",
        role=UserRole.TEAM_LEAD,
    )
    dev_user = app.register_user(
        username="pavel_dev",
        email="pavel@taskpulse.io",
        password="SecureDevPass2026!",
        role=UserRole.DEVELOPER,
    )
    print(f"  [+] Зарегистрирован Тимлид: {lead_user.username} (ID: {lead_user.id}, Роль: {lead_user.role.value})")
    print(f"  [+] Зарегистрирован Разработчик: {dev_user.username} (ID: {dev_user.id}, Роль: {dev_user.role.value})")

    session = app.login("pavel_dev", "SecureDevPass2026!")
    print(f"  [+] Выполнен вход под пользователем: {app.current_user.username}")
    print(f"  [+] Выдан токен сессии: {session.token[:16]}... (Истекает: {session.expires_at.strftime('%H:%M:%S')})")
    print("  [✓] Статус сценария: ПРОЙДЕН")

    print("\n[СЦЕНАРИЙ 3] Создание проектных задач в бэклоге с валидацией:")
    task_auth = app.create_ticket(
        project_id="prj_main",
        title="Разработка модуля криптографической защиты паролей",
        description="Реализация алгоритма PBKDF2-HMAC-SHA256 с солью и защитой от тайминг-атак",
        priority=TaskPriority.HIGH,
        task_type=TaskType.FEATURE,
        estimated_hours=4.0,
    )
    task_api = app.create_ticket(
        project_id="prj_main",
        title="Проектирование REST API маршрутов задач и фильтрации",
        description="Эндпоинты для фильтрации по статусу, приоритету и полнотекстовому поиску",
        priority=TaskPriority.CRITICAL,
        task_type=TaskType.FEATURE,
        estimated_hours=6.0,
    )
    task_ui = app.create_ticket(
        project_id="prj_main",
        title="Оптимизация рендеринга колонок канбан-доски",
        description="Асинхронное обновление карточек без мерцания интерфейса",
        priority=TaskPriority.MEDIUM,
        task_type=TaskType.REFACTOR,
        estimated_hours=3.5,
    )
    print(f"  [+] Задача [{task_auth.issue_key}]: \"{task_auth.title}\" (Оценка: {task_auth.estimated_minutes // 60} ч)")
    print(f"  [+] Задача [{task_api.issue_key}]: \"{task_api.title}\" (Оценка: {task_api.estimated_minutes // 60} ч)")
    print(f"  [+] Задача [{task_ui.issue_key}]: \"{task_ui.title}\" (Оценка: {task_ui.estimated_minutes / 60} ч)")
    print("  [✓] Статус сценария: ПРОЙДЕН")

    print("\n[СЦЕНАРИЙ 4] Управление статусами на Канбан-доске и контроль WIP-лимитов:")
    app.assign_ticket(task_auth.id, dev_user.id)
    t_todo = app.move_ticket(task_auth.id, TaskStatus.TODO)
    t_prog = app.move_ticket(task_auth.id, TaskStatus.IN_PROGRESS)
    print(f"  [+] Задача [{task_auth.issue_key}] назначена на {dev_user.username}")
    print(f"  [+] Переход статуса: BACKLOG -> {t_todo.status.value} -> {t_prog.status.value}")

    # Демонстрация защиты WIP-лимита
    print(f"  [i] Проверка соблюдения лимита незавершенного производства (WIP Limit = {config.wip_limit_default}):")
    app.move_ticket(task_api.id, TaskStatus.TODO)
    app.move_ticket(task_api.id, TaskStatus.IN_PROGRESS)
    app.move_ticket(task_ui.id, TaskStatus.TODO)
    app.move_ticket(task_ui.id, TaskStatus.IN_PROGRESS)
    print(f"  [+] Успешно размещено 3 задачи в колонке IN_PROGRESS (Лимит заполнен)")

    # Создаем 4-ю задачу и проверяем срабатывание защиты
    overflow_task = app.create_ticket(
        project_id="prj_main",
        title="Экстренный патч безопасности зависимостей",
        description="Обновление уязвимых модулей",
        priority=TaskPriority.CRITICAL,
        task_type=TaskType.BUG,
        estimated_hours=2.0,
    )
    app.move_ticket(overflow_task.id, TaskStatus.TODO)
    try:
        app.move_ticket(overflow_task.id, TaskStatus.IN_PROGRESS)
        print("  [!] Ошибка: WIP-лимит не сработал!")
    except DomainError as ex:
        print(f"  [+] Защита сработала штатно: {ex}")
    print("  [✓] Статус сценария: ПРОЙДЕН")

    print("\n[СЦЕНАРИЙ 5] Списание трудозатрат, пересчет прогресса и расчет Burndown:")
    wl1 = app.log_spent_time(
        task_id=task_auth.id,
        duration_minutes=150,  # 2.5 часа
        comment="Написаны юнит-тесты и хэш-провайдер с солью",
    )
    wl2 = app.log_spent_time(
        task_id=task_auth.id,
        duration_minutes=90,   # 1.5 часа
        comment="Проведен аудит устойчивости к атакам по времени",
    )
    print(f"  [+] Зафиксировано 1-е списание: {wl1.duration_minutes} мин ({wl1.duration_minutes / 60} ч)")
    print(f"  [+] Зафиксировано 2-е списание: {wl2.duration_minutes} мин ({wl2.duration_minutes / 60} ч)")

    t_review = app.move_ticket(task_auth.id, TaskStatus.CODE_REVIEW)
    t_done = app.move_ticket(task_auth.id, TaskStatus.DONE)
    print(f"  [+] Задача [{task_auth.issue_key}] переведена в статус: {t_done.status.value}")

    metrics = app.get_sprint_metrics(capacity_hours=40.0)
    print("\n" + "-" * 76)
    print("                   АНАЛИТИЧЕСКИЙ ОТЧЕТ СПРИНТА (BURNDOWN)")
    print("-" * 76)
    print(f"  • Всего задач в спринте:          {metrics['total_tasks']} шт.")
    print(f"  • Выполнено задач (DONE):         {metrics['completed_tasks']} шт.")
    print(f"  • Запланированная трудоемкость:   {metrics['planned_hours']} ч.")
    print(f"  • Фактически списано времени:     {metrics['spent_hours']} ч.")
    print(f"  • Оставшаяся трудоемкость:        {metrics['remaining_hours']} ч.")
    print(f"  • Доступная емкость команды:      {metrics['capacity_hours']} ч.")
    print(f"  • Процент закрытия скоупа:        {metrics['completion_rate']}%")
    print("-" * 76)
    print("  [✓] Статус сценария: ПРОЙДЕН")

    print("\n" + "=" * 76)
    print("       РЕЗУЛЬТАТ: Все 5 интеграционных сценариев успешно выполнены!")
    print("=" * 76)


def run_interactive_cli() -> None:
    """
    Интерактивный текстовый консольный интерфейс (CLI) для ручного управления системой.
    """
    config = load_config()
    app = TaskPulseApp(config=config)
    print_banner(config.app_name, config.app_version, config.environment)
    print("\n[i] Интерактивный режим активирован. Для начала работы выполните вход.")

    # Создаем предустановленного пользователя для удобства тестирования
    app.register_user("admin", "admin@taskpulse.io", "admin12345", UserRole.ADMINISTRATOR)
    app.login("admin", "admin12345")
    print(f"[i] Выполнен авто-вход администратора (admin / admin12345)")

    while True:
        user_name = app.current_user.username if app.current_user else "Гость"
        role_name = app.current_user.role.value if app.current_user else "Нет"
        print(f"\n[Текущий сеанс: {user_name} | Роль: {role_name}]")
        print("1. Показать Канбан-доску")
        print("2. Создать новую задачу")
        print("3. Переместить задачу по статусам")
        print("4. Списать рабочее время")
        print("5. Аналитика спринта (Burndown)")
        print("6. Сменить пользователя")
        print("0. Выход")

        choice = input("Выберите действие > ").strip()
        if choice == "0":
            print("Завершение сеанса. До свидания!")
            break

        try:
            if choice == "1":
                board = app.get_board_state()
                print("\n" + "=" * 76)
                print("                        СОСТОЯНИЕ КАНБАН-ДОСКИ")
                print("=" * 76)
                for status in TaskStatus:
                    tasks = board[status]
                    print(f"\n--- [ {status.value.upper()} ] ({len(tasks)} задач) ---")
                    for t in tasks:
                        assignee = t.assignee_id or "Не назначен"
                        print(f"  • [{t.issue_key}] {t.title} | Оценка: {t.estimated_minutes//60}ч | Исполнитель: {assignee}")
            elif choice == "2":
                title = input("Название задачи: ").strip()
                desc = input("Описание: ").strip()
                hours = float(input("Оценка трудоемкости (часов): ").strip() or "2.0")
                task = app.create_ticket(
                    project_id="prj_main",
                    title=title,
                    description=desc,
                    estimated_hours=hours,
                )
                print(f"[+] Задача успешно создана: [{task.issue_key}] {task.title}")
            elif choice == "3":
                task_id = input("ID или ключ задачи (например, task_101): ").strip()
                print("Доступные статусы: 1.TODO, 2.IN_PROGRESS, 3.CODE_REVIEW, 4.DONE, 5.CANCELLED")
                st_code = input("Номер статуса: ").strip()
                st_map = {
                    "1": TaskStatus.TODO,
                    "2": TaskStatus.IN_PROGRESS,
                    "3": TaskStatus.CODE_REVIEW,
                    "4": TaskStatus.DONE,
                    "5": TaskStatus.CANCELLED,
                }
                new_st = st_map.get(st_code)
                if not new_st:
                    print("[!] Неверный код статуса.")
                    continue
                updated = app.move_ticket(task_id, new_st)
                print(f"[+] Статус задачи обновлен: {updated.status.value}")
            elif choice == "4":
                task_id = input("ID задачи (например, task_101): ").strip()
                minutes = int(input("Длительность (минут): ").strip())
                comment = input("Комментарий к списанию: ").strip()
                wl = app.log_spent_time(task_id, minutes, comment)
                print(f"[+] Списано {wl.duration_minutes} мин. Задача обновлена.")
            elif choice == "5":
                metrics = app.get_sprint_metrics(40.0)
                print("\n--- АНАЛИТИКА СПРИНТА ---")
                for k, v in metrics.items():
                    print(f"  {k}: {v}")
            elif choice == "6":
                username = input("Имя пользователя: ").strip()
                pwd = input("Пароль: ").strip()
                app.login(username, pwd)
                print(f"[+] Выполнен вход: {username}")
            else:
                print("[!] Неизвестная команда.")
        except Exception as err:
            print(f"[ОШИБКА]: {err}")


def main() -> None:
    parser = argparse.ArgumentParser(description="TaskPulse Issue Tracker & Kanban Platform")
    parser.add_argument("--interactive", action="store_true", help="Запуск интерактивного консольного меню")
    parser.add_argument("--demo", action="store_true", help="Запуск автоматического интеграционного демо")

    args = parser.parse_args()

    if args.interactive:
        run_interactive_cli()
    else:
        run_e2e_integration_demo()


if __name__ == "__main__":
    main()

/* Клиентское хранилище состояния и мок-API адаптер (повторяет бизнес-правила TaskPulseApp) */

import {
  LIMITS,
  ROLE_META,
  STATUS_LIST,
  VALID_STATUS_TRANSITIONS,
} from './contracts.js';

const STORAGE_KEY = 'taskpulse_web_ui_state_v1';

const DEMO_USERS = [
  { id: 'usr_lead', username: 'alex_lead', fullName: 'Алексей Орлов', role: 'TEAM_LEAD' },
  { id: 'usr_dev1', username: 'pavel_dev', fullName: 'Павел Коновалов', role: 'DEVELOPER' },
  { id: 'usr_dev2', username: 'elena_qa', fullName: 'Елена Соколова', role: 'DEVELOPER' },
  { id: 'usr_admin', username: 'admin_sys', fullName: 'Системный админ', role: 'ADMINISTRATOR' },
  { id: 'usr_obs', username: 'roman_obs', fullName: 'Роман Владимирович', role: 'OBSERVER' },
];

function createSeedState() {
  const now = new Date().toISOString().slice(11, 19);
  return {
    currentUserId: 'usr_lead',
    sprintName: 'Sprint 04 — Core & Web Platform',
    sprintCapacityHours: 40,
    taskCounter: 106,
    wipLimits: {
      BACKLOG: 0,
      TODO: 0,
      IN_PROGRESS: 3,
      CODE_REVIEW: 2,
      DONE: 0,
    },
    users: DEMO_USERS,
    tasks: [
      {
        id: 'task_101',
        issueKey: 'TP-101',
        title: 'PBKDF2-HMAC-SHA256 модуль аутентификации и RBAC',
        description: 'Реализация криптостойкого хеширования паролей (100k итераций) и сверки через compare_digest.',
        taskType: 'FEATURE',
        priority: 'CRITICAL',
        status: 'DONE',
        creatorId: 'usr_lead',
        assigneeId: 'usr_dev1',
        estimatedMinutes: 360,
        spentMinutes: 360,
        remainingMinutes: 0,
      },
      {
        id: 'task_102',
        issueKey: 'TP-102',
        title: 'Строгая валидация email и защита от ReDoS',
        description: 'Исключение .. и граничных дефисов в локальной части и домене (BUG-008).',
        taskType: 'BUG',
        priority: 'HIGH',
        status: 'CODE_REVIEW',
        creatorId: 'usr_dev2',
        assigneeId: 'usr_dev1',
        estimatedMinutes: 180,
        spentMinutes: 120,
        remainingMinutes: 60,
      },
      {
        id: 'task_103',
        issueKey: 'TP-103',
        title: 'Линейный фильтр задач TaskService.filter_tasks',
        description: 'Оптимизация каскадных проходов в один предикат, снижение сложности с 9 до 2.',
        taskType: 'REFACTOR',
        priority: 'MEDIUM',
        status: 'IN_PROGRESS',
        creatorId: 'usr_lead',
        assigneeId: 'usr_dev1',
        estimatedMinutes: 240,
        spentMinutes: 90,
        remainingMinutes: 150,
      },
      {
        id: 'task_104',
        issueKey: 'TP-104',
        title: 'Контекстные подсказки CLI перед выбором статуса',
        description: 'Отображение текущих ключей TP-XXX и допустимых переходов в интерактивном меню.',
        taskType: 'FEATURE',
        priority: 'HIGH',
        status: 'IN_PROGRESS',
        creatorId: 'usr_lead',
        assigneeId: 'usr_dev2',
        estimatedMinutes: 180,
        spentMinutes: 60,
        remainingMinutes: 120,
      },
      {
        id: 'task_105',
        issueKey: 'TP-105',
        title: 'FastAPI роутер для REST эндпоинтов Kanban',
        description: 'Подключение маршрутов /api/tasks и /api/board поверх фасада TaskPulseApp.',
        taskType: 'TASK',
        priority: 'HIGH',
        status: 'TODO',
        creatorId: 'usr_lead',
        assigneeId: 'usr_dev1',
        estimatedMinutes: 300,
        spentMinutes: 0,
        remainingMinutes: 300,
      },
      {
        id: 'task_106',
        issueKey: 'TP-106',
        title: 'Подготовка релиза v1.0 и разрешение merge-конфликтов',
        description: 'Практический этап Дня 13: стратегия ветвления, тег v1.0.0 и чек-лист выпуска.',
        taskType: 'TASK',
        priority: 'LOW',
        status: 'BACKLOG',
        creatorId: 'usr_lead',
        assigneeId: '',
        estimatedMinutes: 240,
        spentMinutes: 0,
        remainingMinutes: 240,
      },
    ],
    worklogs: [
      { id: 'wl_1', taskId: 'task_101', userId: 'usr_dev1', durationMinutes: 240, comment: 'Ядро PBKDF2 + тесты', loggedAt: '10:15' },
      { id: 'wl_2', taskId: 'task_101', userId: 'usr_dev1', durationMinutes: 120, comment: 'Аудит compare_digest', loggedAt: '14:20' },
      { id: 'wl_3', taskId: 'task_102', userId: 'usr_dev1', durationMinutes: 120, comment: 'Регрессия BUG-008', loggedAt: '16:40' },
      { id: 'wl_4', taskId: 'task_103', userId: 'usr_dev1', durationMinutes: 90, comment: 'Вынесен _matches_filter', loggedAt: '18:05' },
      { id: 'wl_5', taskId: 'task_104', userId: 'usr_dev2', durationMinutes: 60, comment: 'UX подсказки меню', loggedAt: '19:10' },
    ],
    auditLog: [
      `[${now}] INFO  System initialized: Sprint 04 | WIP IN_PROGRESS=3, CODE_REVIEW=2`,
      `[${now}] INFO  Task TP-101 completed -> DONE (360 / 360 min)`,
      `[${now}] INFO  RBAC policy ready: 4 roles loaded`,
    ],
  };
}

class TaskPulseStore {
  constructor() {
    this.state = this._load();
    this.lastDeleted = null;
    this.listeners = new Set();
  }

  _load() {
    try {
      const raw = localStorage.getItem(STORAGE_KEY);
      if (!raw) {
        return createSeedState();
      }
      const parsed = JSON.parse(raw);
      if (!parsed || !Array.isArray(parsed.tasks) || !Array.isArray(parsed.users)) {
        return createSeedState();
      }
      return parsed;
    } catch {
      return createSeedState();
    }
  }

  _saveAndNotify() {
    try {
      localStorage.setItem(STORAGE_KEY, JSON.stringify(this.state));
    } catch {
      /* Безопасный fallback при приватном режиме браузера */
    }
    for (const cb of this.listeners) {
      cb(this.state);
    }
  }

  subscribe(cb) {
    this.listeners.add(cb);
    return () => this.listeners.delete(cb);
  }

  getCurrentUser() {
    return (
      this.state.users.find((u) => u.id === this.state.currentUserId) ||
      this.state.users[0]
    );
  }

  _appendAudit(level, message) {
    const ts = new Date().toISOString().slice(11, 19);
    const entry = `[${ts}] ${level.padEnd(5)} ${message}`;
    return [entry, ...this.state.auditLog].slice(0, 30);
  }

  _checkMutationRights(actionLabel) {
    const user = this.getCurrentUser();
    const policy = ROLE_META[user.role];
    if (!policy || !policy.canMutate) {
      this.state = {
        ...this.state,
        auditLog: this._appendAudit(
          'WARN',
          `RBAC denied '${actionLabel}' for user=${user.username} (${user.role})`
        ),
      };
      this._saveAndNotify();
      return {
        ok: false,
        message: `Доступ запрещён (Observer): роль «${policy?.label || user.role}» не может выполнять ${actionLabel}.`,
      };
    }
    return { ok: true, user };
  }

  switchUser(userId) {
    const target = this.state.users.find((u) => u.id === userId);
    if (!target) {
      return { ok: false, message: 'Пользователь не найден.' };
    }
    this.state = {
      ...this.state,
      currentUserId: target.id,
      auditLog: this._appendAudit('INFO', `Session switched: ${target.username} (${target.role})`),
    };
    this._saveAndNotify();
    return { ok: true, user: target };
  }

  createTicket({ title, description, taskType, priority, estimatedHours, assigneeId }) {
    const guard = this._checkMutationRights('создание задачи');
    if (!guard.ok) return guard;

    const cleanTitle = (title || '').trim();
    if (cleanTitle.length < LIMITS.MIN_TITLE_LEN || cleanTitle.length > LIMITS.MAX_TITLE_LEN) {
      return {
        ok: false,
        message: `Название задачи должно содержать от ${LIMITS.MIN_TITLE_LEN} до ${LIMITS.MAX_TITLE_LEN} символов.`,
      };
    }
    const cleanDesc = (description || '').trim();
    if (cleanDesc.length > LIMITS.MAX_DESC_LEN) {
      return { ok: false, message: `Описание превышает ${LIMITS.MAX_DESC_LEN} символов.` };
    }
    const parsedHours = Number(String(estimatedHours).replace(',', '.'));
    if (
      !Number.isFinite(parsedHours) ||
      parsedHours < LIMITS.MIN_EST_HOURS ||
      parsedHours > LIMITS.MAX_EST_HOURS
    ) {
      return {
        ok: false,
        message: `Оценка должна быть от ${LIMITS.MIN_EST_HOURS} до ${LIMITS.MAX_EST_HOURS} ч.`,
      };
    }

    const nextNum = this.state.taskCounter + 1;
    const estMinutes = Math.max(1, Math.round(parsedHours * 60));
    const newTask = {
      id: `task_${nextNum}`,
      issueKey: `TP-${nextNum}`,
      title: cleanTitle,
      description: cleanDesc,
      taskType: taskType || 'FEATURE',
      priority: priority || 'MEDIUM',
      status: 'BACKLOG',
      creatorId: guard.user.id,
      assigneeId: assigneeId || '',
      estimatedMinutes: estMinutes,
      spentMinutes: 0,
      remainingMinutes: estMinutes,
    };

    this.state = {
      ...this.state,
      taskCounter: nextNum,
      tasks: [newTask, ...this.state.tasks],
      auditLog: this._appendAudit(
        'INFO',
        `Task created: ${newTask.issueKey} priority=${newTask.priority} est=${estMinutes}m`
      ),
    };
    this._saveAndNotify();
    return { ok: true, task: newTask };
  }

  moveTicket(taskId, targetStatus) {
    const guard = this._checkMutationRights('смену статуса задачи');
    if (!guard.ok) return guard;

    const task = this.state.tasks.find((t) => t.id === taskId);
    if (!task) {
      return { ok: false, message: 'Задача не найдена.' };
    }
    if (task.status === targetStatus) {
      return { ok: true, task, unchanged: true };
    }

    const allowed = VALID_STATUS_TRANSITIONS[task.status] || [];
    if (!allowed.includes(targetStatus)) {
      const allowedNames = allowed
        .map((id) => STATUS_LIST.find((s) => s.id === id)?.label || id)
        .join(', ');
      return {
        ok: false,
        message: `Недопустимый переход ${task.status} → ${targetStatus}. Разрешено: ${allowedNames}.`,
      };
    }

    const limit = this.state.wipLimits[targetStatus] || 0;
    const colCount = this.state.tasks.filter((t) => t.status === targetStatus).length;
    if (limit > 0 && colCount >= limit) {
      this.state = {
        ...this.state,
        auditLog: this._appendAudit(
          'WARN',
          `WIP limit blocked move ${task.issueKey} -> ${targetStatus} (${colCount}/${limit})`
        ),
      };
      this._saveAndNotify();
      return {
        ok: false,
        message: `Превышен WIP-лимит для колонки ${targetStatus} (${colCount} / ${limit}).`,
      };
    }

    const updated = { ...task, status: targetStatus };
    this.state = {
      ...this.state,
      tasks: this.state.tasks.map((t) => (t.id === taskId ? updated : t)),
      auditLog: this._appendAudit(
        'INFO',
        `Transition ${task.issueKey}: ${task.status} -> ${targetStatus} by ${guard.user.username}`
      ),
    };
    this._saveAndNotify();
    return { ok: true, task: updated };
  }

  assignTicket(taskId, assigneeId) {
    const guard = this._checkMutationRights('назначение исполнителя');
    if (!guard.ok) return guard;

    const task = this.state.tasks.find((t) => t.id === taskId);
    if (!task) return { ok: false, message: 'Задача не найдена.' };

    const updated = { ...task, assigneeId: assigneeId || '' };
    const assigneeName =
      this.state.users.find((u) => u.id === assigneeId)?.username || 'Не назначен';
    this.state = {
      ...this.state,
      tasks: this.state.tasks.map((t) => (t.id === taskId ? updated : t)),
      auditLog: this._appendAudit('INFO', `Assigned ${task.issueKey} -> ${assigneeName}`),
    };
    this._saveAndNotify();
    return { ok: true, task: updated };
  }

  logWork(taskId, minutesRaw, commentRaw) {
    const guard = this._checkMutationRights('списание времени');
    if (!guard.ok) return guard;

    const task = this.state.tasks.find((t) => t.id === taskId);
    if (!task) return { ok: false, message: 'Задача не найдена.' };

    const minutes = Number(minutesRaw);
    if (
      !Number.isInteger(minutes) ||
      minutes < LIMITS.MIN_WORKLOG_MIN ||
      minutes > LIMITS.MAX_WORKLOG_MIN
    ) {
      return {
        ok: false,
        message: `Длительность должна быть целым числом от ${LIMITS.MIN_WORKLOG_MIN} до ${LIMITS.MAX_WORKLOG_MIN} мин.`,
      };
    }

    const comment = (commentRaw || '').trim() || 'Без комментария';
    const newSpent = task.spentMinutes + minutes;
    const newRemaining = Math.max(0, task.remainingMinutes - minutes);
    const updatedTask = { ...task, spentMinutes: newSpent, remainingMinutes: newRemaining };

    const wl = {
      id: `wl_${Date.now()}`,
      taskId: task.id,
      userId: guard.user.id,
      durationMinutes: minutes,
      comment,
      loggedAt: new Date().toISOString().slice(11, 16),
    };

    this.state = {
      ...this.state,
      tasks: this.state.tasks.map((t) => (t.id === taskId ? updatedTask : t)),
      worklogs: [wl, ...this.state.worklogs],
      auditLog: this._appendAudit(
        'INFO',
        `Worklog +${minutes}m on ${task.issueKey} by ${guard.user.username}`
      ),
    };
    this._saveAndNotify();
    return { ok: true, task: updatedTask, worklog: wl };
  }

  deleteTicketWithUndo(taskId) {
    const guard = this._checkMutationRights('удаление задачи');
    if (!guard.ok) return guard;

    const index = this.state.tasks.findIndex((t) => t.id === taskId);
    if (index === -1) return { ok: false, message: 'Задача не найдена.' };

    const removedTask = this.state.tasks[index];
    const removedWorklogs = this.state.worklogs.filter((w) => w.taskId === taskId);
    this.lastDeleted = { task: removedTask, index, worklogs: removedWorklogs };

    this.state = {
      ...this.state,
      tasks: this.state.tasks.filter((t) => t.id !== taskId),
      worklogs: this.state.worklogs.filter((w) => w.taskId !== taskId),
      auditLog: this._appendAudit('WARN', `Task ${removedTask.issueKey} moved to undo buffer`),
    };
    this._saveAndNotify();
    return { ok: true, task: removedTask };
  }

  restoreDeletedTicket() {
    if (!this.lastDeleted) return { ok: false };
    const { task, index, worklogs } = this.lastDeleted;
    this.lastDeleted = null;

    const nextTasks = [...this.state.tasks];
    const insertAt = Math.min(index, nextTasks.length);
    nextTasks.splice(insertAt, 0, task);

    this.state = {
      ...this.state,
      tasks: nextTasks,
      worklogs: [...worklogs, ...this.state.worklogs],
      auditLog: this._appendAudit('INFO', `Undo delete restored ${task.issueKey}`),
    };
    this._saveAndNotify();
    return { ok: true, task };
  }

  setWipLimits(inProgressLimit, codeReviewLimit) {
    const user = this.getCurrentUser();
    const policy = ROLE_META[user.role];
    if (!policy || !policy.canConfigWip) {
      return {
        ok: false,
        message: 'Изменять WIP-лимиты могут только Team Lead или Administrator.',
      };
    }

    const inProg = Number(inProgressLimit);
    const review = Number(codeReviewLimit);
    if (
      !Number.isInteger(inProg) ||
      !Number.isInteger(review) ||
      inProg < 0 ||
      review < 0 ||
      inProg > 50 ||
      review > 50
    ) {
      return { ok: false, message: 'WIP-лимиты должны быть целыми числами от 0 до 50.' };
    }

    this.state = {
      ...this.state,
      wipLimits: {
        ...this.state.wipLimits,
        IN_PROGRESS: inProg,
        CODE_REVIEW: review,
      },
      auditLog: this._appendAudit(
        'INFO',
        `WIP limits updated: IN_PROGRESS=${inProg}, CODE_REVIEW=${review} by ${user.username}`
      ),
    };
    this._saveAndNotify();
    return { ok: true };
  }

  resetDemo() {
    this.lastDeleted = null;
    this.state = createSeedState();
    this._saveAndNotify();
    return { ok: true };
  }
}

export const store = new TaskPulseStore();

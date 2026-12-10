/* Клиентский адаптер состояния: работает поверх Python REST API + SQLite (с автономным fallback на статике) */

import {
  LIMITS,
  ROLE_META,
  STATUS_LIST,
  VALID_STATUS_TRANSITIONS,
} from './contracts.js';

const STORAGE_KEY = 'taskpulse_web_ui_state_v1';

const EMPTY_STATE = {
  currentUserId: '',
  sprintName: 'Sprint 04 — Core & Web Platform',
  sprintCapacityHours: 40,
  taskCounter: 100,
  wipLimits: { BACKLOG: 0, TODO: 0, IN_PROGRESS: 3, CODE_REVIEW: 2, DONE: 0 },
  users: [],
  tasks: [],
  worklogs: [],
  auditLog: [],
};

function createOfflineSeedState() {
  const now = new Date().toISOString().slice(11, 19);
  return {
    currentUserId: 'usr_lead',
    sprintName: 'Sprint 04 — Offline Static Preview',
    sprintCapacityHours: 40,
    taskCounter: 101,
    wipLimits: { BACKLOG: 0, TODO: 0, IN_PROGRESS: 3, CODE_REVIEW: 2, DONE: 0 },
    users: [
      { id: 'usr_lead', username: 'alex_lead', fullName: 'Алексей Орлов', role: 'TEAM_LEAD' },
      { id: 'usr_obs', username: 'roman_obs', fullName: 'Роман Владимирович', role: 'OBSERVER' },
    ],
    tasks: [
      {
        id: 'task_101',
        issueKey: 'TP-101',
        title: 'Демо-задача статического режима',
        description: 'Запустите python -m src.main --web для подключения к SQLite.',
        taskType: 'TASK',
        priority: 'MEDIUM',
        status: 'TODO',
        creatorId: 'usr_lead',
        assigneeId: 'usr_lead',
        estimatedMinutes: 120,
        spentMinutes: 0,
        remainingMinutes: 120,
      },
    ],
    worklogs: [],
    auditLog: [`[${now}] INFO  Offline preview mode (API unavailable)`],
  };
}

class TaskPulseStore {
  constructor() {
    this.state = { ...EMPTY_STATE };
    this.isServerMode = false;
    this.lastDeleted = null;
    this.listeners = new Set();
  }

  _notify() {
    for (const cb of this.listeners) {
      cb(this.state);
    }
  }

  subscribe(cb) {
    this.listeners.add(cb);
    return () => this.listeners.delete(cb);
  }

  getCurrentUser() {
    if (!this.state.users.length) {
      return { id: '', username: 'loading', fullName: 'Загрузка...', role: 'OBSERVER' };
    }
    return (
      this.state.users.find((u) => u.id === this.state.currentUserId) ||
      this.state.users[0]
    );
  }

  async _apiRequest(url, method = 'GET', payload = null) {
    const opts = {
      method,
      credentials: 'same-origin',
      headers: { Accept: 'application/json' },
    };
    if (payload !== null) {
      opts.headers['Content-Type'] = 'application/json';
      opts.body = JSON.stringify(payload);
    }
    const resp = await fetch(url, opts);
    const data = await resp.json().catch(() => ({}));
    if (!resp.ok || data.ok === false) {
      return {
        ok: false,
        code: data.code || 'API_ERROR',
        message: data.message || `Ошибка сервера (HTTP ${resp.status}).`,
      };
    }
    if (data.state) {
      this.state = data.state;
      this._notify();
    }
    return { ok: true, ...data };
  }

  async init() {
    try {
      const resp = await fetch('/api/state', {
        method: 'GET',
        credentials: 'same-origin',
        headers: { Accept: 'application/json' },
      });
      if (resp.ok) {
        this.state = await resp.json();
        this.isServerMode = true;
        this._notify();
        return;
      }
    } catch {
      /* Fallback на автономный режим, если страница открыта без Python-сервера */
    }
    this.isServerMode = false;
    this.state = this._loadOffline();
    this._notify();
  }

  _loadOffline() {
    try {
      const raw = localStorage.getItem(STORAGE_KEY);
      if (raw) {
        const parsed = JSON.parse(raw);
        if (parsed && Array.isArray(parsed.tasks) && Array.isArray(parsed.users)) {
          return parsed;
        }
      }
    } catch {
      /* игнор */
    }
    return createOfflineSeedState();
  }

  _saveOffline() {
    try {
      localStorage.setItem(STORAGE_KEY, JSON.stringify(this.state));
    } catch {
      /* игнор */
    }
    this._notify();
  }

  async switchUser(userId) {
    if (this.isServerMode) {
      return this._apiRequest('/api/auth/switch', 'POST', { userId });
    }
    const target = this.state.users.find((u) => u.id === userId);
    if (!target) return { ok: false, message: 'Пользователь не найден.' };
    this.state = { ...this.state, currentUserId: target.id };
    this._saveOffline();
    return { ok: true, user: target };
  }

  async createTicket(payload) {
    if (this.isServerMode) {
      return this._apiRequest('/api/tasks', 'POST', payload);
    }
    const cleanTitle = (payload.title || '').trim();
    if (cleanTitle.length < LIMITS.MIN_TITLE_LEN) {
      return { ok: false, message: `Минимум ${LIMITS.MIN_TITLE_LEN} символа в названии.` };
    }
    const nextNum = this.state.taskCounter + 1;
    const estMinutes = Math.max(1, Math.round((Number(payload.estimatedHours) || 2) * 60));
    const task = {
      id: `task_${nextNum}`,
      issueKey: `TP-${nextNum}`,
      title: cleanTitle,
      description: (payload.description || '').trim(),
      taskType: payload.taskType || 'FEATURE',
      priority: payload.priority || 'MEDIUM',
      status: 'BACKLOG',
      creatorId: this.state.currentUserId,
      assigneeId: payload.assigneeId || '',
      estimatedMinutes: estMinutes,
      spentMinutes: 0,
      remainingMinutes: estMinutes,
    };
    this.state = { ...this.state, taskCounter: nextNum, tasks: [task, ...this.state.tasks] };
    this._saveOffline();
    return { ok: true, task };
  }

  async moveTicket(taskId, targetStatus) {
    if (this.isServerMode) {
      return this._apiRequest(`/api/tasks/${encodeURIComponent(taskId)}/status`, 'PATCH', {
        status: targetStatus,
      });
    }
    const task = this.state.tasks.find((t) => t.id === taskId);
    if (!task) return { ok: false, message: 'Задача не найдена.' };
    if (task.status === targetStatus) return { ok: true, task, unchanged: true };
    const allowed = VALID_STATUS_TRANSITIONS[task.status] || [];
    if (!allowed.includes(targetStatus)) {
      const names = allowed.map((id) => STATUS_LIST.find((s) => s.id === id)?.label || id).join(', ');
      return { ok: false, message: `Недопустимый переход. Разрешено: ${names}.` };
    }
    const updated = { ...task, status: targetStatus };
    this.state = {
      ...this.state,
      tasks: this.state.tasks.map((t) => (t.id === taskId ? updated : t)),
    };
    this._saveOffline();
    return { ok: true, task: updated };
  }

  async assignTicket(taskId, assigneeId) {
    if (this.isServerMode) {
      return this._apiRequest(`/api/tasks/${encodeURIComponent(taskId)}/assignee`, 'PATCH', {
        assigneeId: assigneeId || '',
      });
    }
    const task = this.state.tasks.find((t) => t.id === taskId);
    if (!task) return { ok: false, message: 'Задача не найдена.' };
    const updated = { ...task, assigneeId: assigneeId || '' };
    this.state = {
      ...this.state,
      tasks: this.state.tasks.map((t) => (t.id === taskId ? updated : t)),
    };
    this._saveOffline();
    return { ok: true, task: updated };
  }

  async logWork(taskId, durationMinutes, comment) {
    if (this.isServerMode) {
      return this._apiRequest(`/api/tasks/${encodeURIComponent(taskId)}/worklogs`, 'POST', {
        durationMinutes,
        comment: comment || '',
      });
    }
    const task = this.state.tasks.find((t) => t.id === taskId);
    if (!task) return { ok: false, message: 'Задача не найдена.' };
    const mins = Number(durationMinutes);
    if (!Number.isInteger(mins) || mins < LIMITS.MIN_WORKLOG_MIN || mins > LIMITS.MAX_WORKLOG_MIN) {
      return { ok: false, message: 'Длительность должна быть целым числом от 1 до 1440 мин.' };
    }
    const wl = {
      id: `wl_${Date.now()}`,
      taskId: task.id,
      userId: this.state.currentUserId,
      durationMinutes: mins,
      comment: (comment || '').trim() || 'Без комментария',
      loggedAt: new Date().toISOString().slice(11, 16),
    };
    const updated = {
      ...task,
      spentMinutes: task.spentMinutes + mins,
      remainingMinutes: Math.max(0, task.remainingMinutes - mins),
    };
    this.state = {
      ...this.state,
      tasks: this.state.tasks.map((t) => (t.id === taskId ? updated : t)),
      worklogs: [wl, ...this.state.worklogs],
    };
    this._saveOffline();
    return { ok: true, task: updated, worklog: wl };
  }

  async deleteTicketWithUndo(taskId) {
    if (this.isServerMode) {
      return this._apiRequest(`/api/tasks/${encodeURIComponent(taskId)}`, 'DELETE');
    }
    const idx = this.state.tasks.findIndex((t) => t.id === taskId);
    if (idx === -1) return { ok: false, message: 'Задача не найдена.' };
    const removed = this.state.tasks[idx];
    this.lastDeleted = removed;
    this.state = {
      ...this.state,
      tasks: this.state.tasks.filter((t) => t.id !== taskId),
    };
    this._saveOffline();
    return { ok: true, task: removed };
  }

  async restoreDeletedTicket() {
    if (this.isServerMode) {
      return this._apiRequest('/api/tasks/restore', 'POST');
    }
    if (!this.lastDeleted) return { ok: false };
    const task = this.lastDeleted;
    this.lastDeleted = null;
    this.state = { ...this.state, tasks: [task, ...this.state.tasks] };
    this._saveOffline();
    return { ok: true, task };
  }

  async setWipLimits(inProgressLimit, codeReviewLimit) {
    if (this.isServerMode) {
      return this._apiRequest('/api/settings/wip', 'PUT', {
        inProgressLimit,
        codeReviewLimit,
      });
    }
    const policy = ROLE_META[this.getCurrentUser().role];
    if (!policy || !policy.canConfigWip) {
      return { ok: false, message: 'Доступ запрещён.' };
    }
    this.state = {
      ...this.state,
      wipLimits: { ...this.state.wipLimits, IN_PROGRESS: Number(inProgressLimit), CODE_REVIEW: Number(codeReviewLimit) },
    };
    this._saveOffline();
    return { ok: true };
  }

  async resetDemo() {
    if (this.isServerMode) {
      return this._apiRequest('/api/demo/reset', 'POST');
    }
    this.state = createOfflineSeedState();
    this._saveOffline();
    return { ok: true };
  }
}

export const store = new TaskPulseStore();

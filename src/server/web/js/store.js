/* Клиентский стор состояния: REST API + SQLite + WebSocket (и оффлайн-демо на статике) */

import {
  LIMITS,
  ROLE_META,
  STATUS_LIST,
  VALID_STATUS_TRANSITIONS,
} from './contracts.js?v=1.1.0';

const STORAGE_KEY = 'taskpulse_web_ui_state_v2';

const EMPTY_STATE = {
  currentUserId: '',
  sprintName: 'Sprint 01 — Основной поток',
  activeSprintId: 'spr_default',
  sprints: [],
  sprintCapacityHours: 40,
  taskCounter: 100,
  wipLimits: { BACKLOG: 0, TODO: 0, IN_PROGRESS: 3, CODE_REVIEW: 2, DONE: 0 },
  users: [],
  onlineUserIds: [],
  tasks: [],
  worklogs: [],
  comments: [],
  attachments: [],
  personalNotes: [],
  auditLog: [],
  features: { allowDemoSwitch: true, publicRegister: true, environment: 'development', maxUploadMb: 10 },
};

function createOfflineSeedState() {
  const now = new Date().toISOString().slice(11, 19);
  return {
    ...EMPTY_STATE,
    currentUserId: 'usr_lead',
    taskCounter: 101,
    sprints: [{ id: 'spr_default', name: 'Sprint 01 — Offline Preview', goal: 'Демонстрация UI', status: 'ACTIVE' }],
    users: [
      { id: 'usr_lead', username: 'alex_lead', fullName: 'Алексей Орлов', role: 'TEAM_LEAD' },
      { id: 'usr_obs', username: 'roman_obs', fullName: 'Роман Владимирович', role: 'OBSERVER' },
    ],
    tasks: [
      {
        id: 'task_101',
        issueKey: 'TP-101',
        title: 'Демо-задача статического режима',
        description: 'Запустите python -m src.main --web для подключения к SQLite, чатам и файлам.',
        taskType: 'TASK',
        priority: 'MEDIUM',
        status: 'TODO',
        creatorId: 'usr_lead',
        assigneeId: 'usr_lead',
        sprintId: 'spr_default',
        estimatedMinutes: 120,
        spentMinutes: 0,
        remainingMinutes: 120,
      },
    ],
    auditLog: [`[${now}] INFO  Offline preview mode (API unavailable)`],
  };
}

class TaskPulseStore {
  constructor() {
    this.state = { ...EMPTY_STATE };
    this.isServerMode = false;
    this.needsAuth = false;
    this.authFeatures = { allowDemoSwitch: true, publicRegister: true, environment: 'development', maxUploadMb: 10 };
    this.selectedSprintId = 'ALL';
    this.lastDeleted = null;
    this.listeners = new Set();
    this.realtimeHandlers = new Set();
    this._ws = null;
    this._wsConnected = false;
    this._reconnectTimer = null;
  }

  _notify() {
    for (const cb of this.listeners) cb(this.state);
  }

  subscribe(cb) {
    this.listeners.add(cb);
    return () => this.listeners.delete(cb);
  }

  onRealtime(cb) {
    this.realtimeHandlers.add(cb);
    return () => this.realtimeHandlers.delete(cb);
  }

  isOnlineConnected() {
    return this._wsConnected;
  }

  getCurrentUser() {
    if (!this.state.currentUserId || !this.state.users.length) {
      return { id: '', username: 'guest', fullName: 'Гость', role: 'OBSERVER' };
    }
    return this.state.users.find((u) => u.id === this.state.currentUserId) || { id: '', username: 'guest', fullName: 'Гость', role: 'OBSERVER' };
  }

  setSelectedSprint(sprintId) {
    this.selectedSprintId = sprintId || 'ALL';
    this._notify();
  }

  async _apiRequest(url, method = 'GET', payload = null) {
    const opts = { method, credentials: 'same-origin', headers: { Accept: 'application/json' } };
    if (payload !== null) {
      opts.headers['Content-Type'] = 'application/json';
      opts.body = JSON.stringify(payload);
    }
    const resp = await fetch(url, opts);
    const data = await resp.json().catch(() => ({}));
    if (resp.status === 401 && url !== '/api/auth/login') {
      this.needsAuth = true;
      this._notify();
    }
    if (!resp.ok || data.ok === false) {
      return { ok: false, status: resp.status, code: data.code || 'API_ERROR', message: data.message || `Ошибка сервера (HTTP ${resp.status}).` };
    }
    if (data.state) {
      this.state = data.state;
      this.needsAuth = false;
      this._notify();
    }
    return { ok: true, ...data };
  }

  async refreshState() {
    if (!this.isServerMode) return false;
    try {
      const resp = await fetch('/api/state', { method: 'GET', credentials: 'same-origin', headers: { Accept: 'application/json' } });
      if (resp.status === 401) {
        this.needsAuth = true;
        this.state = { ...EMPTY_STATE, features: this.authFeatures };
        this._notify();
        return false;
      }
      if (resp.ok) {
        this.state = await resp.json();
        this.needsAuth = !this.state.currentUserId;
        if (this.selectedSprintId === 'ALL' && this.state.activeSprintId) {
          this.selectedSprintId = this.state.activeSprintId;
        }
        this._notify();
        return true;
      }
    } catch { /* ignore */ }
    return false;
  }

  connectRealtime() {
    if (!this.isServerMode || this.needsAuth) return;
    if (this._ws && (this._ws.readyState === WebSocket.OPEN || this._ws.readyState === WebSocket.CONNECTING)) return;
    const proto = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
    const wsUrl = `${proto}//${window.location.host}/ws`;
    try {
      const ws = new WebSocket(wsUrl);
      this._ws = ws;
      ws.addEventListener('open', () => {
        this._wsConnected = true;
        this._notify();
      });
      ws.addEventListener('message', (ev) => {
        try {
          const msg = JSON.parse(ev.data);
          if (msg.event === 'presence' && Array.isArray(msg.data?.onlineUserIds)) {
            this.state = { ...this.state, onlineUserIds: msg.data.onlineUserIds };
            this._notify();
          } else if (msg.event === 'board_updated' || msg.event === 'team_updated') {
            this.refreshState();
          }
          for (const h of this.realtimeHandlers) h(msg);
        } catch { /* ignore */ }
      });
      ws.addEventListener('close', () => {
        this._wsConnected = false;
        this._ws = null;
        this._notify();
        if (this.isServerMode && !this.needsAuth && !this._reconnectTimer) {
          this._reconnectTimer = setTimeout(() => {
            this._reconnectTimer = null;
            this.connectRealtime();
          }, 3000);
        }
      });
    } catch { /* ignore */ }
  }

  disconnectRealtime() {
    if (this._reconnectTimer) {
      clearTimeout(this._reconnectTimer);
      this._reconnectTimer = null;
    }
    if (this._ws) {
      try { this._ws.close(); } catch { /* ignore */ }
      this._ws = null;
    }
    this._wsConnected = false;
  }

  async init() {
    try {
      const meResp = await fetch('/api/auth/me', { method: 'GET', credentials: 'same-origin', headers: { Accept: 'application/json' } });
      if (meResp.ok) {
        const me = await meResp.json();
        this.isServerMode = true;
        this.authFeatures = me.features || this.authFeatures;
        if (!me.authenticated && !this.authFeatures.allowDemoSwitch) {
          this.needsAuth = true;
          this.state = { ...EMPTY_STATE, features: this.authFeatures };
          this._notify();
          return;
        }
        const ok = await this.refreshState();
        if (!ok || !this.state.currentUserId) {
          this.needsAuth = true;
        } else {
          this.connectRealtime();
        }
        this._notify();
        return;
      }
    } catch { /* fallback to offline */ }

    this.isServerMode = false;
    this.needsAuth = false;
    this.state = this._loadOffline();
    this.selectedSprintId = this.state.activeSprintId || 'ALL';
    this._notify();
  }

  _loadOffline() {
    try {
      const raw = localStorage.getItem(STORAGE_KEY);
      if (raw) {
        const parsed = JSON.parse(raw);
        if (parsed && Array.isArray(parsed.tasks) && Array.isArray(parsed.users)) return parsed;
      }
    } catch { /* ignore */ }
    return createOfflineSeedState();
  }

  _saveOffline() {
    try { localStorage.setItem(STORAGE_KEY, JSON.stringify(this.state)); } catch { /* ignore */ }
    this._notify();
  }

  async loginUser(username, password) {
    const res = await this._apiRequest('/api/auth/login', 'POST', { username, password });
    if (res.ok) {
      this.needsAuth = false;
      if (this.state.activeSprintId) this.selectedSprintId = this.state.activeSprintId;
      this.connectRealtime();
    }
    return res;
  }

  async registerUser(payload) {
    const res = await this._apiRequest('/api/auth/register', 'POST', payload);
    if (res.ok) {
      this.needsAuth = false;
      if (this.state.activeSprintId) this.selectedSprintId = this.state.activeSprintId;
      this.connectRealtime();
    }
    return res;
  }

  async logoutUser() {
    this.disconnectRealtime();
    if (this.isServerMode) {
      await fetch('/api/auth/logout', { method: 'POST', credentials: 'same-origin' });
    }
    this.needsAuth = true;
    this.state = { ...EMPTY_STATE, features: this.authFeatures };
    this._notify();
    return { ok: true };
  }

  async switchUser(userId) {
    if (this.isServerMode) {
      const res = await this._apiRequest('/api/auth/switch', 'POST', { userId });
      if (res.ok) {
        this.needsAuth = false;
        this.disconnectRealtime();
        this.connectRealtime();
      }
      return res;
    }
    const target = this.state.users.find((u) => u.id === userId);
    if (!target) return { ok: false, message: 'Пользователь не найден.' };
    this.state = { ...this.state, currentUserId: target.id };
    this._saveOffline();
    return { ok: true, user: target };
  }

  async updateUserRole(userId, role) {
    return this._apiRequest(`/api/auth/users/${encodeURIComponent(userId)}/role`, 'PATCH', { role });
  }

  async createSprint(payload) {
    const res = await this._apiRequest('/api/sprints', 'POST', payload);
    if (res.ok && res.sprint) this.selectedSprintId = res.sprint.id;
    return res;
  }

  async activateSprint(sprintId) {
    return this._apiRequest(`/api/sprints/${encodeURIComponent(sprintId)}/activate`, 'PATCH');
  }

  async createTicket(payload) {
    const sprintId = this.selectedSprintId && this.selectedSprintId !== 'ALL' ? this.selectedSprintId : this.state.activeSprintId;
    if (this.isServerMode) {
      return this._apiRequest('/api/tasks', 'POST', { ...payload, sprintId: sprintId || null });
    }
    const cleanTitle = (payload.title || '').trim();
    if (cleanTitle.length < LIMITS.MIN_TITLE_LEN) return { ok: false, message: `Минимум ${LIMITS.MIN_TITLE_LEN} символа в названии.` };
    const nextNum = this.state.taskCounter + 1;
    const estMinutes = Math.max(1, Math.round((Number(payload.estimatedHours) || 2) * 60));
    const task = {
      id: `task_${nextNum}`, issueKey: `TP-${nextNum}`, title: cleanTitle, description: (payload.description || '').trim(),
      taskType: payload.taskType || 'FEATURE', priority: payload.priority || 'MEDIUM', status: 'BACKLOG',
      creatorId: this.state.currentUserId, assigneeId: payload.assigneeId || '', sprintId: sprintId || 'spr_default',
      estimatedMinutes: estMinutes, spentMinutes: 0, remainingMinutes: estMinutes,
    };
    this.state = { ...this.state, taskCounter: nextNum, tasks: [task, ...this.state.tasks] };
    this._saveOffline();
    return { ok: true, task };
  }

  async moveTicket(taskId, targetStatus) {
    if (this.isServerMode) return this._apiRequest(`/api/tasks/${encodeURIComponent(taskId)}/status`, 'PATCH', { status: targetStatus });
    const task = this.state.tasks.find((t) => t.id === taskId);
    if (!task) return { ok: false, message: 'Задача не найдена.' };
    if (task.status === targetStatus) return { ok: true, task, unchanged: true };
    const allowed = VALID_STATUS_TRANSITIONS[task.status] || [];
    if (!allowed.includes(targetStatus)) return { ok: false, message: 'Недопустимый переход статуса.' };
    const updated = { ...task, status: targetStatus };
    this.state = { ...this.state, tasks: this.state.tasks.map((t) => (t.id === taskId ? updated : t)) };
    this._saveOffline();
    return { ok: true, task: updated };
  }

  async assignTicket(taskId, assigneeId) {
    if (this.isServerMode) return this._apiRequest(`/api/tasks/${encodeURIComponent(taskId)}/assignee`, 'PATCH', { assigneeId: assigneeId || '' });
    const updated = this.state.tasks.find((t) => t.id === taskId);
    if (!updated) return { ok: false, message: 'Задача не найдена.' };
    this.state = { ...this.state, tasks: this.state.tasks.map((t) => (t.id === taskId ? { ...t, assigneeId: assigneeId || '' } : t)) };
    this._saveOffline();
    return { ok: true, task: updated };
  }

  async claimTicket(taskId) {
    if (this.isServerMode) return this._apiRequest(`/api/tasks/${encodeURIComponent(taskId)}/claim`, 'POST');
    return this.assignTicket(taskId, this.state.currentUserId);
  }

  async assignTaskSprint(taskId, sprintId) {
    if (this.isServerMode) return this._apiRequest(`/api/tasks/${encodeURIComponent(taskId)}/sprint`, 'PATCH', { sprintId: sprintId || null });
    return { ok: true };
  }

  async logWork(taskId, durationMinutes, comment) {
    if (this.isServerMode) return this._apiRequest(`/api/tasks/${encodeURIComponent(taskId)}/worklogs`, 'POST', { durationMinutes, comment: comment || '' });
    const mins = Number(durationMinutes);
    if (!Number.isInteger(mins) || mins < LIMITS.MIN_WORKLOG_MIN || mins > LIMITS.MAX_WORKLOG_MIN) return { ok: false, message: 'От 1 до 1440 мин.' };
    const wl = { id: `wl_${Date.now()}`, taskId, userId: this.state.currentUserId, durationMinutes: mins, comment: (comment || '').trim() || 'Без комментария', loggedAt: new Date().toISOString().slice(11, 16) };
    this.state = { ...this.state, worklogs: [wl, ...this.state.worklogs] };
    this._saveOffline();
    return { ok: true, worklog: wl, task: this.state.tasks.find((t) => t.id === taskId) };
  }

  async addComment(taskId, body) {
    return this._apiRequest(`/api/tasks/${encodeURIComponent(taskId)}/comments`, 'POST', { body });
  }

  async deleteComment(taskId, commentId) {
    return this._apiRequest(`/api/tasks/${encodeURIComponent(taskId)}/comments/${encodeURIComponent(commentId)}`, 'DELETE');
  }

  async uploadAttachment(taskId, file) {
    const fd = new FormData();
    fd.append('file', file);
    const resp = await fetch(`/api/tasks/${encodeURIComponent(taskId)}/attachments`, {
      method: 'POST',
      credentials: 'same-origin',
      body: fd,
    });
    const data = await resp.json().catch(() => ({}));
    if (!resp.ok || data.ok === false) {
      return { ok: false, message: data.message || `Ошибка загрузки (HTTP ${resp.status}).` };
    }
    if (data.state) {
      this.state = data.state;
      this._notify();
    }
    return { ok: true, ...data };
  }

  async deleteAttachment(attId) {
    return this._apiRequest(`/api/attachments/${encodeURIComponent(attId)}`, 'DELETE');
  }

  async fetchChatMessages(channel = 'general', recipientId = '') {
    const qs = new URLSearchParams({ channel, recipientId });
    return this._apiRequest(`/api/chats/messages?${qs.toString()}`, 'GET');
  }

  async sendChatMessage(channel = 'general', recipientId = '', body = '') {
    return this._apiRequest('/api/chats/messages', 'POST', { channel, recipientId, body });
  }

  async upsertNote(payload) {
    const res = await this._apiRequest('/api/notes', 'POST', payload);
    if (res.ok && Array.isArray(res.notes)) {
      this.state = { ...this.state, personalNotes: res.notes };
      this._notify();
    }
    return res;
  }

  async deleteNote(noteId) {
    const res = await this._apiRequest(`/api/notes/${encodeURIComponent(noteId)}`, 'DELETE');
    if (res.ok && Array.isArray(res.notes)) {
      this.state = { ...this.state, personalNotes: res.notes };
      this._notify();
    }
    return res;
  }

  async deleteTicketWithUndo(taskId) {
    if (this.isServerMode) return this._apiRequest(`/api/tasks/${encodeURIComponent(taskId)}`, 'DELETE');
    const removed = this.state.tasks.find((t) => t.id === taskId);
    if (!removed) return { ok: false, message: 'Задача не найдена.' };
    this.lastDeleted = removed;
    this.state = { ...this.state, tasks: this.state.tasks.filter((t) => t.id !== taskId) };
    this._saveOffline();
    return { ok: true, task: removed };
  }

  async restoreDeletedTicket() {
    if (this.isServerMode) return this._apiRequest('/api/tasks/restore', 'POST');
    if (!this.lastDeleted) return { ok: false };
    const task = this.lastDeleted;
    this.lastDeleted = null;
    this.state = { ...this.state, tasks: [task, ...this.state.tasks] };
    this._saveOffline();
    return { ok: true, task };
  }

  async setWipLimits(inProgressLimit, codeReviewLimit) {
    if (this.isServerMode) return this._apiRequest('/api/settings/wip', 'PUT', { inProgressLimit, codeReviewLimit });
    const policy = ROLE_META[this.getCurrentUser().role];
    if (!policy || !policy.canConfigWip) return { ok: false, message: 'Доступ запрещён.' };
    this.state = { ...this.state, wipLimits: { ...this.state.wipLimits, IN_PROGRESS: Number(inProgressLimit), CODE_REVIEW: Number(codeReviewLimit) } };
    this._saveOffline();
    return { ok: true };
  }

  async resetDemo() {
    if (this.isServerMode) return this._apiRequest('/api/demo/reset', 'POST');
    this.state = createOfflineSeedState();
    this._saveOffline();
    return { ok: true };
  }
}

export const store = new TaskPulseStore();

/* Модальные диалоги (создание тикета, детали + Worklog) и система Toast с Undo */

import { STATUS_LIST, getAllowedTargets } from './contracts.js';
import { createIcon } from './icons.js';

export function showToast(message, { variant = 'ok', undoLabel = '', onUndo = null } = {}) {
  const stack = document.getElementById('toastStack');
  if (!stack) return;

  const toast = document.createElement('div');
  toast.className = `toast ${variant === 'danger' ? 'is-danger' : 'is-ok'}`;

  const body = document.createElement('div');
  body.className = 'toast-body';
  body.appendChild(createIcon(variant === 'danger' ? 'alert' : 'check', 16));
  const msgSpan = document.createElement('span');
  msgSpan.textContent = message;
  body.appendChild(msgSpan);
  toast.appendChild(body);

  if (undoLabel && typeof onUndo === 'function') {
    const undoBtn = document.createElement('button');
    undoBtn.type = 'button';
    undoBtn.className = 'btn btn-secondary';
    undoBtn.textContent = undoLabel;
    undoBtn.addEventListener('click', () => {
      onUndo();
      toast.remove();
    });
    toast.appendChild(undoBtn);
  }

  stack.appendChild(toast);
  setTimeout(() => {
    toast.remove();
  }, undoLabel ? 6500 : 4000);
}

export function initCreateModal({ getState, onCreate }) {
  const backdrop = document.getElementById('createModalBackdrop');
  const form = document.getElementById('createTaskForm');
  const titleInput = document.getElementById('createTitleInput');
  const descInput = document.getElementById('createDescInput');
  const typeSelect = document.getElementById('createTypeSelect');
  const prioSelect = document.getElementById('createPrioritySelect');
  const hoursInput = document.getElementById('createHoursInput');
  const assigneeSelect = document.getElementById('createAssigneeSelect');
  const errBox = document.getElementById('createFormError');

  const close = () => {
    backdrop.hidden = true;
    errBox.hidden = true;
    errBox.textContent = '';
  };

  const open = () => {
    const state = getState();
    assigneeSelect.replaceChildren();
    const emptyOpt = document.createElement('option');
    emptyOpt.value = '';
    emptyOpt.textContent = 'Не назначен';
    assigneeSelect.appendChild(emptyOpt);
    for (const u of state.users) {
      const opt = document.createElement('option');
      opt.value = u.id;
      opt.textContent = `${u.fullName} (@${u.username})`;
      assigneeSelect.appendChild(opt);
    }
    form.reset();
    hoursInput.value = '4.0';
    errBox.hidden = true;
    backdrop.hidden = false;
    titleInput.focus();
  };

  document.getElementById('closeCreateModalBtn').addEventListener('click', close);
  document.getElementById('cancelCreateBtn').addEventListener('click', close);
  backdrop.addEventListener('click', (e) => {
    if (e.target === backdrop) close();
  });

  form.addEventListener('submit', async (e) => {
    e.preventDefault();
    const res = await onCreate({
      title: titleInput.value,
      description: descInput.value,
      taskType: typeSelect.value,
      priority: prioSelect.value,
      estimatedHours: hoursInput.value,
      assigneeId: assigneeSelect.value,
    });
    if (!res.ok) {
      errBox.replaceChildren(createIcon('alert', 14));
      const t = document.createElement('span');
      t.textContent = res.message;
      errBox.appendChild(t);
      errBox.hidden = false;
      return;
    }
    close();
  });

  return { open, close };
}

export function initDetailModal({
  getState,
  canMutate,
  onMove,
  onAssign,
  onLogWork,
  onDelete,
}) {
  const backdrop = document.getElementById('detailModalBackdrop');
  const keyEl = document.getElementById('detailIssueKey');
  const titleEl = document.getElementById('detailModalTitle');
  const descEl = document.getElementById('detailDescription');
  const transBox = document.getElementById('detailTransitionButtons');
  const assigneeSelect = document.getElementById('detailAssigneeSelect');
  const timeSummary = document.getElementById('detailTimeSummary');
  const worklogForm = document.getElementById('worklogForm');
  const minInput = document.getElementById('worklogMinutesInput');
  const commInput = document.getElementById('worklogCommentInput');
  const submitWorklogBtn = document.getElementById('submitWorklogBtn');
  const worklogList = document.getElementById('detailWorklogList');
  const deleteBtn = document.getElementById('deleteTaskBtn');

  let activeTaskId = null;

  const close = () => {
    backdrop.hidden = true;
    activeTaskId = null;
  };

  const renderBody = () => {
    const state = getState();
    const task = state.tasks.find((t) => t.id === activeTaskId);
    if (!task) {
      close();
      return;
    }
    const editable = canMutate();

    keyEl.textContent = `${task.issueKey} · ${task.status}`;
    titleEl.textContent = task.title;
    descEl.textContent = task.description || 'Описание не указано.';
    timeSummary.textContent = `Списано ${task.spentMinutes} / Оценка ${task.estimatedMinutes} мин`;

    /* Кнопки допустимых переходов Kanban */
    transBox.replaceChildren();
    const targets = getAllowedTargets(task.status);
    for (const targetId of targets) {
      const label = STATUS_LIST.find((s) => s.id === targetId)?.label || targetId;
      const btn = document.createElement('button');
      btn.type = 'button';
      btn.className = 'btn btn-tertiary';
      btn.disabled = !editable;
      btn.textContent = `Перевести в ${label}`;
      btn.addEventListener('click', async () => {
        await onMove(task.id, targetId);
        renderBody();
      });
      transBox.appendChild(btn);
    }

    /* Исполнитель */
    assigneeSelect.replaceChildren();
    const noneOpt = document.createElement('option');
    noneOpt.value = '';
    noneOpt.textContent = 'Не назначен';
    assigneeSelect.appendChild(noneOpt);
    for (const u of state.users) {
      const opt = document.createElement('option');
      opt.value = u.id;
      opt.textContent = `${u.fullName} (@${u.username})`;
      if (task.assigneeId === u.id) opt.selected = true;
      assigneeSelect.appendChild(opt);
    }
    assigneeSelect.disabled = !editable;

    minInput.disabled = !editable;
    commInput.disabled = !editable;
    submitWorklogBtn.disabled = !editable;
    deleteBtn.disabled = !editable;

    /* Список списаний */
    worklogList.replaceChildren();
    const logs = state.worklogs.filter((w) => w.taskId === task.id);
    if (logs.length === 0) {
      const empty = document.createElement('div');
      empty.className = 'field-hint';
      empty.textContent = 'Записей о списанном времени пока нет.';
      worklogList.appendChild(empty);
    } else {
      for (const w of logs) {
        const item = document.createElement('div');
        item.className = 'worklog-item';
        const author = state.users.find((u) => u.id === w.userId)?.username || w.userId;
        const left = document.createElement('span');
        left.textContent = `@${author}: ${w.comment}`;
        const right = document.createElement('span');
        right.className = 'task-key';
        right.textContent = `+${w.durationMinutes} мин (${w.loggedAt})`;
        item.append(left, right);
        worklogList.appendChild(item);
      }
    }
  };

  assigneeSelect.addEventListener('change', async () => {
    if (!activeTaskId) return;
    await onAssign(activeTaskId, assigneeSelect.value);
    renderBody();
  });

  worklogForm.addEventListener('submit', async (e) => {
    e.preventDefault();
    if (!activeTaskId) return;
    const ok = await onLogWork(activeTaskId, minInput.value, commInput.value);
    if (ok) {
      commInput.value = '';
      renderBody();
    }
  });

  deleteBtn.addEventListener('click', async () => {
    if (!activeTaskId) return;
    const targetId = activeTaskId;
    close();
    await onDelete(targetId);
  });

  document.getElementById('closeDetailModalBtn').addEventListener('click', close);
  document.getElementById('doneDetailBtn').addEventListener('click', close);
  backdrop.addEventListener('click', (e) => {
    if (e.target === backdrop) close();
  });

  return {
    open: (taskId) => {
      activeTaskId = taskId;
      renderBody();
      backdrop.hidden = false;
    },
    refresh: () => {
      if (activeTaskId && !backdrop.hidden) renderBody();
    },
  };
}

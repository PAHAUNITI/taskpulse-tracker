/* Модальные диалоги (создание тикета, детали + обсуждение/файлы/Worklog) и Toast с Undo */

import { STATUS_LIST, getAllowedTargets } from './contracts.js?v=1.1.0';
import { createIcon } from './icons.js?v=1.1.0';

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
  setTimeout(() => toast.remove(), undoLabel ? 6500 : 4000);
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

function formatBytes(bytes) {
  if (bytes < 1024) return `${bytes} Б`;
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} КБ`;
  return `${(bytes / (1024 * 1024)).toFixed(2)} МБ`;
}

export function initDetailModal({
  getState,
  getCurrentUser,
  canMutate,
  onMove,
  onAssign,
  onClaim,
  onChangeSprint,
  onAddComment,
  onDeleteComment,
  onUploadFile,
  onDeleteFile,
  onLogWork,
  onDelete,
}) {
  const backdrop = document.getElementById('detailModalBackdrop');
  const keyEl = document.getElementById('detailIssueKey');
  const titleEl = document.getElementById('detailModalTitle');
  const descEl = document.getElementById('detailDescription');
  const transBox = document.getElementById('detailTransitionButtons');
  const assigneeSelect = document.getElementById('detailAssigneeSelect');
  const claimBtn = document.getElementById('claimTaskBtn');
  const sprintSelect = document.getElementById('detailSprintSelect');
  const timeSummary = document.getElementById('detailTimeSummary');
  const worklogForm = document.getElementById('worklogForm');
  const minInput = document.getElementById('worklogMinutesInput');
  const commInput = document.getElementById('worklogCommentInput');
  const submitWorklogBtn = document.getElementById('submitWorklogBtn');
  const worklogList = document.getElementById('detailWorklogList');
  const commentForm = document.getElementById('commentForm');
  const commentBodyInput = document.getElementById('commentBodyInput');
  const commentList = document.getElementById('detailCommentList');
  const attachmentForm = document.getElementById('attachmentForm');
  const attachmentInput = document.getElementById('attachmentFileInput');
  const attachmentList = document.getElementById('detailAttachmentList');
  const deleteBtn = document.getElementById('deleteTaskBtn');

  let activeTaskId = null;
  let activeTab = 'comments';

  const close = () => {
    backdrop.hidden = true;
    activeTaskId = null;
  };

  const setTab = (tabName) => {
    activeTab = tabName;
    for (const btn of document.querySelectorAll('[data-detail-tab]')) {
      btn.classList.toggle('is-active', btn.dataset.detailTab === tabName);
    }
    document.getElementById('panelDetailComments').hidden = tabName !== 'comments';
    document.getElementById('panelDetailFiles').hidden = tabName !== 'files';
    document.getElementById('panelDetailWorklog').hidden = tabName !== 'worklog';
  };

  for (const btn of document.querySelectorAll('[data-detail-tab]')) {
    btn.addEventListener('click', () => setTab(btn.dataset.detailTab));
  }

  const renderComments = (state, task, me, editable) => {
    commentList.replaceChildren();
    const comments = (state.comments || []).filter((c) => c.taskId === task.id);
    if (!comments.length) {
      const empty = document.createElement('div');
      empty.className = 'field-hint';
      empty.textContent = 'Обсуждений и заметок к задаче пока нет.';
      commentList.appendChild(empty);
      return;
    }
    const isPriv = me.role === 'ADMINISTRATOR' || me.role === 'TEAM_LEAD';
    for (const c of comments) {
      const item = document.createElement('div');
      item.className = 'comment-item';
      const left = document.createElement('div');
      const author = state.users.find((u) => u.id === c.authorId);
      const meta = document.createElement('div');
      meta.className = 'comment-meta';
      meta.textContent = `${author ? author.fullName : 'Пользователь'} (@${author?.username || c.authorId}) · ${(c.createdAt || '').slice(11, 16)}`;
      const body = document.createElement('div');
      body.className = 'comment-body';
      body.textContent = c.body;
      left.append(meta, body);
      item.appendChild(left);

      if (editable && (c.authorId === me.id || isPriv)) {
        const del = document.createElement('button');
        del.type = 'button';
        del.className = 'btn btn-ghost';
        del.textContent = 'Удалить';
        del.addEventListener('click', async () => {
          await onDeleteComment(task.id, c.id);
          renderBody();
        });
        item.appendChild(del);
      }
      commentList.appendChild(item);
    }
  };

  const renderAttachments = (state, task, me, editable) => {
    attachmentList.replaceChildren();
    const files = (state.attachments || []).filter((a) => a.taskId === task.id);
    if (!files.length) {
      const empty = document.createElement('div');
      empty.className = 'field-hint';
      empty.textContent = 'К задаче пока не прикреплено ни одного файла.';
      attachmentList.appendChild(empty);
      return;
    }
    const isPriv = me.role === 'ADMINISTRATOR' || me.role === 'TEAM_LEAD';
    for (const f of files) {
      const item = document.createElement('div');
      item.className = 'attachment-item';
      const left = document.createElement('div');
      const nameEl = document.createElement('div');
      nameEl.className = 'comment-body';
      nameEl.textContent = f.originalName;
      const meta = document.createElement('div');
      meta.className = 'comment-meta';
      const up = state.users.find((u) => u.id === f.uploaderId);
      meta.textContent = `${formatBytes(f.sizeBytes)} · загрузил @${up?.username || f.uploaderId}`;
      left.append(nameEl, meta);

      const acts = document.createElement('div');
      acts.className = 'attachment-actions';
      const dl = document.createElement('a');
      dl.className = 'btn btn-secondary';
      dl.href = `/api/attachments/${encodeURIComponent(f.id)}/download`;
      dl.textContent = 'Скачать';
      acts.appendChild(dl);

      if (editable && (f.uploaderId === me.id || isPriv)) {
        const del = document.createElement('button');
        del.type = 'button';
        del.className = 'btn btn-ghost';
        del.textContent = 'Удалить';
        del.addEventListener('click', async () => {
          await onDeleteFile(f.id);
          renderBody();
        });
        acts.appendChild(del);
      }
      item.append(left, acts);
      attachmentList.appendChild(item);
    }
  };

  const renderBody = () => {
    const state = getState();
    const task = state.tasks.find((t) => t.id === activeTaskId);
    if (!task) {
      close();
      return;
    }
    const me = getCurrentUser();
    const editable = canMutate();
    const isLeadOrAdmin = me.role === 'ADMINISTRATOR' || me.role === 'TEAM_LEAD';

    keyEl.textContent = `${task.issueKey} · ${task.status}`;
    titleEl.textContent = task.title;
    descEl.textContent = task.description || 'Описание не указано.';
    timeSummary.textContent = `Списано ${task.spentMinutes} / Оценка ${task.estimatedMinutes} мин`;

    transBox.replaceChildren();
    for (const targetId of getAllowedTargets(task.status)) {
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
    assigneeSelect.disabled = !isLeadOrAdmin;
    claimBtn.disabled = !editable || task.assigneeId === me.id;
    claimBtn.textContent = task.assigneeId === me.id ? 'Уже у вас' : 'Взять себе';

    sprintSelect.replaceChildren();
    const noSprintOpt = document.createElement('option');
    noSprintOpt.value = '';
    noSprintOpt.textContent = 'Без спринта';
    sprintSelect.appendChild(noSprintOpt);
    for (const s of state.sprints || []) {
      const opt = document.createElement('option');
      opt.value = s.id;
      opt.textContent = s.name;
      if (task.sprintId === s.id) opt.selected = true;
      sprintSelect.appendChild(opt);
    }
    sprintSelect.disabled = !editable;

    commentBodyInput.disabled = !editable;
    document.getElementById('submitCommentBtn').disabled = !editable;
    attachmentInput.disabled = !editable;
    document.getElementById('submitAttachmentBtn').disabled = !editable;
    minInput.disabled = !editable;
    commInput.disabled = !editable;
    submitWorklogBtn.disabled = !editable;
    deleteBtn.disabled = !editable;

    renderComments(state, task, me, editable);
    renderAttachments(state, task, me, editable);

    worklogList.replaceChildren();
    const logs = state.worklogs.filter((w) => w.taskId === task.id);
    if (!logs.length) {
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

    const cCount = (state.comments || []).filter((c) => c.taskId === task.id).length;
    const fCount = (state.attachments || []).filter((a) => a.taskId === task.id).length;
    document.getElementById('tabDetailComments').textContent = `Обсуждение (${cCount})`;
    document.getElementById('tabDetailFiles').textContent = `Файлы (${fCount})`;
    document.getElementById('tabDetailWorklog').textContent = `Время (${logs.length})`;
  };

  assigneeSelect.addEventListener('change', async () => {
    if (!activeTaskId) return;
    await onAssign(activeTaskId, assigneeSelect.value);
    renderBody();
  });

  claimBtn.addEventListener('click', async () => {
    if (!activeTaskId) return;
    await onClaim(activeTaskId);
    renderBody();
  });

  sprintSelect.addEventListener('change', async () => {
    if (!activeTaskId) return;
    await onChangeSprint(activeTaskId, sprintSelect.value);
    renderBody();
  });

  commentForm.addEventListener('submit', async (e) => {
    e.preventDefault();
    if (!activeTaskId || !commentBodyInput.value.trim()) return;
    const ok = await onAddComment(activeTaskId, commentBodyInput.value);
    if (ok) {
      commentBodyInput.value = '';
      renderBody();
    }
  });

  attachmentForm.addEventListener('submit', async (e) => {
    e.preventDefault();
    if (!activeTaskId || !attachmentInput.files || !attachmentInput.files[0]) return;
    const ok = await onUploadFile(activeTaskId, attachmentInput.files[0]);
    if (ok) {
      attachmentForm.reset();
      renderBody();
    }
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
      setTab(activeTab);
      renderBody();
      backdrop.hidden = false;
    },
    refresh: () => {
      if (activeTaskId && !backdrop.hidden) renderBody();
    },
  };
}

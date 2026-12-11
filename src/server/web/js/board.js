/* Рендеринг Kanban-доски, Бэклога-таблицы, фильтрации и HTML5 Drag-and-Drop */

import {
  PRIORITY_META,
  ROLE_META,
  STATUS_LIST,
  TYPE_META,
  calculateTaskProgress,
  getAllowedTargets,
} from './contracts.js?v=1.1.0';
import { createIcon } from './icons.js?v=1.1.0';

export function buildFilterToolbar(filters, users, onFilterChange) {
  const bar = document.createElement('div');
  bar.className = 'toolbar';

  const searchWrap = document.createElement('div');
  searchWrap.className = 'search-box';
  searchWrap.appendChild(createIcon('search', 16));

  const searchInput = document.createElement('input');
  searchInput.type = 'search';
  searchInput.className = 'input';
  searchInput.placeholder = 'Поиск по ключу TP-101 или названию';
  searchInput.value = filters.query;
  searchInput.setAttribute('aria-label', 'Поиск задач');
  searchInput.addEventListener('input', (e) => {
    onFilterChange({ ...filters, query: e.target.value });
  });
  searchWrap.appendChild(searchInput);
  bar.appendChild(searchWrap);

  const prioSelect = document.createElement('select');
  prioSelect.className = 'select filter-select';
  prioSelect.setAttribute('aria-label', 'Фильтр по приоритету');
  const prioOpts = [
    ['ALL', 'Все приоритеты'],
    ['CRITICAL', 'Critical'],
    ['HIGH', 'High'],
    ['MEDIUM', 'Medium'],
    ['LOW', 'Low'],
  ];
  for (const [val, label] of prioOpts) {
    const opt = document.createElement('option');
    opt.value = val;
    opt.textContent = label;
    if (filters.priority === val) opt.selected = true;
    prioSelect.appendChild(opt);
  }
  prioSelect.addEventListener('change', (e) => {
    onFilterChange({ ...filters, priority: e.target.value });
  });
  bar.appendChild(prioSelect);

  const userSelect = document.createElement('select');
  userSelect.className = 'select filter-select';
  userSelect.setAttribute('aria-label', 'Фильтр по исполнителю');
  const allUsersOpt = document.createElement('option');
  allUsersOpt.value = 'ALL';
  allUsersOpt.textContent = 'Все исполнители';
  userSelect.appendChild(allUsersOpt);

  for (const u of users) {
    const opt = document.createElement('option');
    opt.value = u.id;
    opt.textContent = u.username;
    if (filters.assigneeId === u.id) opt.selected = true;
    userSelect.appendChild(opt);
  }
  userSelect.addEventListener('change', (e) => {
    onFilterChange({ ...filters, assigneeId: e.target.value });
  });
  bar.appendChild(userSelect);

  return bar;
}

export function applyTaskFilters(tasks, filters) {
  const q = (filters.query || '').trim().toLowerCase();
  return tasks.filter((t) => {
    if (filters.sprintId && filters.sprintId !== 'ALL' && (t.sprintId || '') !== filters.sprintId) {
      return false;
    }
    if (filters.priority !== 'ALL' && t.priority !== filters.priority) return false;
    if (filters.assigneeId !== 'ALL' && t.assigneeId !== filters.assigneeId) return false;
    if (!q) return true;
    return (
      t.issueKey.toLowerCase().includes(q) ||
      t.title.toLowerCase().includes(q) ||
      (t.description || '').toLowerCase().includes(q)
    );
  });
}

function createPriorityBadge(priority) {
  const meta = PRIORITY_META[priority] || PRIORITY_META.MEDIUM;
  const span = document.createElement('span');
  span.className = meta.badgeClass ? `badge ${meta.badgeClass}` : 'badge';
  span.appendChild(createIcon(meta.icon, 12));
  const txt = document.createElement('span');
  txt.textContent = meta.label;
  span.appendChild(txt);
  return span;
}

export function renderKanbanBoard({
  state,
  filteredTasks,
  canMutate,
  onOpenTask,
  onMoveTask,
}) {
  const board = document.createElement('div');
  board.className = 'kanban-board';

  const colNodes = new Map();
  let draggedTask = null;

  function highlightTargets(task) {
    const allowed = task ? getAllowedTargets(task.status) : [];
    for (const [colStatus, colEl] of colNodes.entries()) {
      colEl.classList.remove('is-drop-valid', 'is-drop-blocked', 'is-drag-over');
      if (!task || colStatus === task.status) continue;
      if (allowed.includes(colStatus)) {
        colEl.classList.add('is-drop-valid');
      } else {
        colEl.classList.add('is-drop-blocked');
      }
    }
  }

  for (const colMeta of STATUS_LIST) {
    const allInColCount = state.tasks.filter((t) => t.status === colMeta.id).length;
    const visibleInCol = filteredTasks.filter((t) => t.status === colMeta.id);
    const limit = state.wipLimits[colMeta.id] || 0;

    const col = document.createElement('section');
    col.className = 'kanban-col';
    col.dataset.status = colMeta.id;
    colNodes.set(colMeta.id, col);

    const head = document.createElement('div');
    head.className = 'col-head';

    const title = document.createElement('h2');
    title.className = 'col-title';
    title.textContent = colMeta.label;

    const wip = document.createElement('span');
    wip.className = limit > 0 && allInColCount >= limit ? 'col-wip is-full' : 'col-wip';
    wip.textContent = limit > 0 ? `${allInColCount} / ${limit} WIP` : `${allInColCount}`;

    head.appendChild(title);
    head.appendChild(wip);
    col.appendChild(head);

    const cardsWrap = document.createElement('div');
    cardsWrap.className = 'col-cards';

    if (canMutate) {
      col.addEventListener('dragover', (e) => {
        e.preventDefault();
        col.classList.add('is-drag-over');
      });
      col.addEventListener('dragleave', () => {
        col.classList.remove('is-drag-over');
      });
      col.addEventListener('drop', (e) => {
        e.preventDefault();
        col.classList.remove('is-drag-over');
        const taskId = e.dataTransfer?.getData('text/plain') || draggedTask?.id;
        highlightTargets(null);
        if (taskId) {
          onMoveTask(taskId, colMeta.id);
        }
      });
    }

    if (visibleInCol.length === 0) {
      const empty = document.createElement('div');
      empty.className = 'empty-state';
      empty.textContent = 'Нет задач по фильтру';
      cardsWrap.appendChild(empty);
    }

    for (const task of visibleInCol) {
      const card = document.createElement('article');
      card.className = 'task-card';
      card.tabIndex = 0;
      card.draggable = Boolean(canMutate);

      if (canMutate) {
        card.addEventListener('dragstart', (e) => {
          draggedTask = task;
          card.classList.add('is-dragging');
          e.dataTransfer?.setData('text/plain', task.id);
          highlightTargets(task);
        });
        card.addEventListener('dragend', () => {
          draggedTask = null;
          card.classList.remove('is-dragging');
          highlightTargets(null);
        });
      }

      card.addEventListener('click', () => onOpenTask(task.id));
      card.addEventListener('keydown', (e) => {
        if (e.key === 'Enter' || e.key === ' ') {
          e.preventDefault();
          onOpenTask(task.id);
        }
      });

      const top = document.createElement('div');
      top.className = 'task-card-top';
      const keyEl = document.createElement('span');
      keyEl.className = 'task-key';
      keyEl.textContent = task.issueKey;
      top.appendChild(keyEl);
      top.appendChild(createPriorityBadge(task.priority));
      card.appendChild(top);

      const titleEl = document.createElement('div');
      titleEl.className = 'task-title';
      titleEl.textContent = task.title;
      card.appendChild(titleEl);

      const progressPct = calculateTaskProgress(task.spentMinutes, task.estimatedMinutes);
      const track = document.createElement('div');
      track.className = 'task-progress-track';
      const fill = document.createElement('div');
      fill.className = 'task-progress-fill';
      fill.style.width = `${progressPct}%`;
      track.appendChild(fill);
      card.appendChild(track);

      const foot = document.createElement('div');
      foot.className = 'task-card-foot';
      const assignee = state.users.find((u) => u.id === task.assigneeId);
      const userSpan = document.createElement('span');
      userSpan.textContent = assignee ? `@${assignee.username}` : 'Не назначен';

      const rightWrap = document.createElement('span');
      rightWrap.className = 'card-collab-meta';

      const cCnt = (state.comments || []).filter((c) => c.taskId === task.id).length;
      const fCnt = (state.attachments || []).filter((a) => a.taskId === task.id).length;
      if (cCnt > 0) {
        const cc = document.createElement('span');
        cc.className = 'card-collab-chip';
        cc.append(createIcon('chat', 12), Object.assign(document.createElement('span'), { textContent: String(cCnt) }));
        rightWrap.appendChild(cc);
      }
      if (fCnt > 0) {
        const fc = document.createElement('span');
        fc.className = 'card-collab-chip';
        fc.append(createIcon('paperclip', 12), Object.assign(document.createElement('span'), { textContent: String(fCnt) }));
        rightWrap.appendChild(fc);
      }

      const estSpan = document.createElement('span');
      estSpan.className = 'task-key';
      const spentH = Math.round((task.spentMinutes / 60) * 10) / 10;
      const estH = Math.round((task.estimatedMinutes / 60) * 100) / 100;
      estSpan.textContent = `${spentH}/${estH} ч`;
      rightWrap.appendChild(estSpan);

      foot.appendChild(userSpan);
      foot.appendChild(rightWrap);
      card.appendChild(foot);

      cardsWrap.appendChild(card);
    }

    col.appendChild(cardsWrap);
    board.appendChild(col);
  }

  return board;
}

export function renderBacklogTable({ state, filteredTasks, onOpenTask }) {
  const panel = document.createElement('div');
  panel.className = 'panel';

  const wrap = document.createElement('div');
  wrap.className = 'data-table-wrap';

  const table = document.createElement('table');
  table.className = 'data-table';

  const thead = document.createElement('thead');
  const headRow = document.createElement('tr');
  for (const h of ['Ключ', 'Название задачи', 'Статус', 'Приоритет', 'Исполнитель', 'Время (ч)']) {
    const th = document.createElement('th');
    th.textContent = h;
    headRow.appendChild(th);
  }
  thead.appendChild(headRow);
  table.appendChild(thead);

  const tbody = document.createElement('tbody');
  if (filteredTasks.length === 0) {
    const tr = document.createElement('tr');
    const td = document.createElement('td');
    td.colSpan = 6;
    td.textContent = 'Задачи по выбранному фильтру не найдены.';
    tr.appendChild(td);
    tbody.appendChild(tr);
  }

  for (const task of filteredTasks) {
    const tr = document.createElement('tr');
    tr.addEventListener('click', () => onOpenTask(task.id));

    const tdKey = document.createElement('td');
    tdKey.className = 'task-key';
    tdKey.textContent = task.issueKey;

    const tdTitle = document.createElement('td');
    tdTitle.textContent = task.title;

    const tdStatus = document.createElement('td');
    const stBadge = document.createElement('span');
    stBadge.className = task.status === 'DONE' ? 'badge badge-ok' : 'badge';
    stBadge.textContent = STATUS_LIST.find((s) => s.id === task.status)?.label || task.status;
    tdStatus.appendChild(stBadge);

    const tdPrio = document.createElement('td');
    tdPrio.appendChild(createPriorityBadge(task.priority));

    const tdUser = document.createElement('td');
    const userObj = state.users.find((u) => u.id === task.assigneeId);
    tdUser.textContent = userObj ? `${userObj.fullName} (@${userObj.username})` : '—';

    const tdTime = document.createElement('td');
    const spentH = Math.round((task.spentMinutes / 60) * 100) / 100;
    const estH = Math.round((task.estimatedMinutes / 60) * 100) / 100;
    tdTime.textContent = `${spentH} / ${estH}`;

    tr.append(tdKey, tdTitle, tdStatus, tdPrio, tdUser, tdTime);
    tbody.appendChild(tr);
  }

  table.appendChild(tbody);
  wrap.appendChild(table);
  panel.appendChild(wrap);
  return panel;
}

export function getRolePolicy(user) {
  return ROLE_META[user.role] || ROLE_META.OBSERVER;
}

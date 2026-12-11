/* Экран аналитики спринта (Burndown + Timesheet) и экран настроек WIP + аудит */

import { buildTeamRolePanel } from './collab_views.js?v=1.1.0';
import { calculateSprintBurndown } from './contracts.js?v=1.1.0';
import { createIcon } from './icons.js?v=1.1.0';

function drawBurndownCanvas(canvas, metrics) {
  const dpr = window.devicePixelRatio || 1;
  const rect = canvas.getBoundingClientRect();
  const w = Math.max(320, rect.width || 680);
  const h = Math.max(220, rect.height || 260);
  canvas.width = w * dpr;
  canvas.height = h * dpr;

  const ctx = canvas.getContext('2d');
  if (!ctx) return;
  ctx.scale(dpr, dpr);
  ctx.clearRect(0, 0, w, h);

  const padL = 52;
  const padR = 24;
  const padT = 20;
  const padB = 36;
  const plotW = w - padL - padR;
  const plotH = h - padT - padB;
  const maxY = Math.max(10, metrics.plannedHours);
  const days = 7;

  ctx.strokeStyle = 'rgba(255, 255, 255, 0.08)';
  ctx.lineWidth = 1;
  ctx.font = '12px Consolas, monospace';
  ctx.fillStyle = 'rgba(244, 244, 245, 0.48)';

  for (let i = 0; i <= 4; i++) {
    const val = Math.round((maxY * (4 - i)) / 4);
    const y = padT + (plotH * i) / 4;
    ctx.beginPath();
    ctx.moveTo(padL, y);
    ctx.lineTo(w - padR, y);
    ctx.stroke();
    ctx.fillText(`${val}ч`, 8, y + 4);
  }

  for (let d = 0; d < days; d++) {
    const x = padL + (plotW * d) / (days - 1);
    ctx.fillText(`D${d + 1}`, x - 8, h - 10);
  }

  /* Идеальная линия сгорания (пунктир) */
  ctx.save();
  ctx.setLineDash([6, 6]);
  ctx.strokeStyle = 'rgba(244, 244, 245, 0.36)';
  ctx.lineWidth = 2;
  ctx.beginPath();
  ctx.moveTo(padL, padT);
  ctx.lineTo(w - padR, padT + plotH);
  ctx.stroke();
  ctx.restore();

  /* Фактический прогресс к текущему моменту */
  const curDayIdx = 3;
  const xMid = padL + (plotW * curDayIdx) / (days - 1);
  const yStart = padT;
  const yMid1 = padT + plotH * 0.14;
  const yMid2 = padT + plotH * Math.min(0.95, 1 - metrics.remainingHours / maxY);

  ctx.strokeStyle = '#f4f4f5';
  ctx.lineWidth = 2.5;
  ctx.beginPath();
  ctx.moveTo(padL, yStart);
  ctx.lineTo(padL + (plotW * 1.5) / (days - 1), yMid1);
  ctx.lineTo(xMid, yMid2);
  ctx.stroke();

  ctx.fillStyle = '#f4f4f5';
  ctx.beginPath();
  ctx.arc(xMid, yMid2, 4, 0, Math.PI * 2);
  ctx.fill();
}

export function renderAnalyticsView(state, selectedSprintId = 'ALL') {
  const container = document.createElement('div');
  container.className = 'form-stack';
  container.style.maxWidth = 'none';
  container.style.gap = '24px';

  const sprintTasks = selectedSprintId && selectedSprintId !== 'ALL'
    ? state.tasks.filter((t) => (t.sprintId || '') === selectedSprintId)
    : state.tasks;
  const m = calculateSprintBurndown(sprintTasks, state.sprintCapacityHours);

  const kpiGrid = document.createElement('div');
  kpiGrid.className = 'kpi-grid';
  const cards = [
    ['Запланировано', `${m.plannedHours} ч`, `Задач в спринте: ${m.totalTasks}`],
    ['Фактически списано', `${m.spentHours} ч`, `Выработка: ${m.effortRate}%`],
    ['Остаток оценки', `${m.remainingHours} ч`, `Ёмкость команды: ${m.capacityHours} ч`],
    ['Закрыто (Done)', `${m.completionRate}%`, `Завершено задач: ${m.completedTasks} / ${m.totalTasks}`],
  ];
  for (const [lbl, val, sub] of cards) {
    const card = document.createElement('div');
    card.className = 'kpi-card';
    const lEl = document.createElement('div');
    lEl.className = 'kpi-label';
    lEl.textContent = lbl;
    const vEl = document.createElement('div');
    vEl.className = 'kpi-value';
    vEl.textContent = val;
    const sEl = document.createElement('div');
    sEl.className = 'kpi-sub';
    sEl.textContent = sub;
    card.append(lEl, vEl, sEl);
    kpiGrid.appendChild(card);
  }
  container.appendChild(kpiGrid);

  const chartPanel = document.createElement('div');
  chartPanel.className = 'panel';
  const chartTitle = document.createElement('h2');
  chartTitle.textContent = 'Динамика сгорания трудоемкости (Burndown)';
  const chartSub = document.createElement('p');
  chartSub.className = 'field-hint';
  chartSub.textContent = 'Пунктир — плановая траектория, сплошная линия — текущий остаток задач.';

  const wrap = document.createElement('div');
  wrap.className = 'chart-canvas-wrap';
  const canvas = document.createElement('canvas');
  canvas.className = 'chart-canvas';
  wrap.appendChild(canvas);
  chartPanel.append(chartTitle, chartSub, wrap);
  container.appendChild(chartPanel);

  requestAnimationFrame(() => drawBurndownCanvas(canvas, m));

  const timesheetPanel = document.createElement('div');
  timesheetPanel.className = 'panel';
  const tsTitle = document.createElement('h2');
  tsTitle.textContent = 'Табель трудозатрат команды (Timesheet)';
  timesheetPanel.appendChild(tsTitle);

  const tWrap = document.createElement('div');
  tWrap.className = 'data-table-wrap';
  const table = document.createElement('table');
  table.className = 'data-table';

  const thead = document.createElement('thead');
  const hRow = document.createElement('tr');
  for (const col of ['Участник', 'Роль RBAC', 'Записей Worklog', 'Списано (ч)', 'Доля от ёмкости']) {
    const th = document.createElement('th');
    th.textContent = col;
    hRow.appendChild(th);
  }
  thead.appendChild(hRow);
  table.appendChild(thead);

  const tbody = document.createElement('tbody');
  for (const u of state.users) {
    const logs = state.worklogs.filter((w) => w.userId === u.id);
    const totalMin = logs.reduce((acc, w) => acc + w.durationMinutes, 0);
    const hours = Math.round((totalMin / 60) * 100) / 100;
    const share = Math.round((hours / 40) * 100);

    const tr = document.createElement('tr');
    const c1 = document.createElement('td');
    c1.textContent = `${u.fullName} (@${u.username})`;
    const c2 = document.createElement('td');
    c2.textContent = u.role;
    const c3 = document.createElement('td');
    c3.textContent = String(logs.length);
    const c4 = document.createElement('td');
    c4.textContent = `${hours} ч`;
    const c5 = document.createElement('td');
    c5.textContent = `${share}%`;

    tr.append(c1, c2, c3, c4, c5);
    tbody.appendChild(tr);
  }
  table.appendChild(tbody);
  tWrap.appendChild(table);
  timesheetPanel.appendChild(tWrap);
  container.appendChild(timesheetPanel);

  return container;
}

export function renderSettingsView({ state, currentUser, canConfigWip, onSaveWip, onResetDemo, onChangeRole }) {
  const grid = document.createElement('div');
  grid.className = 'settings-grid';

  if (typeof buildTeamRolePanel === 'function') {
    grid.appendChild(
      buildTeamRolePanel({
        state,
        currentUser: currentUser || { id: '', role: 'OBSERVER' },
        canManageRoles: Boolean(canConfigWip),
        onChangeRole: onChangeRole || (() => {}),
      })
    );
  }

  /* Левая колонка: Настройка WIP (Primary слева по оси формы — закон Syzonenko) */
  const wipPanel = document.createElement('div');
  wipPanel.className = 'panel';
  const wipHead = document.createElement('h2');
  wipHead.textContent = 'Лимиты WIP колонок Kanban';
  const wipHint = document.createElement('p');
  wipHint.className = 'field-hint';
  wipHint.textContent =
    'Значение 0 отключает ограничение. Редактирование доступно только Team Lead и Administrator.';

  const form = document.createElement('form');
  form.className = 'form-stack';

  const f1 = document.createElement('label');
  f1.className = 'field';
  const l1 = document.createElement('span');
  l1.className = 'field-label';
  l1.textContent = 'Лимит для колонки In Progress';
  const inProgInput = document.createElement('input');
  inProgInput.type = 'number';
  inProgInput.className = 'input';
  inProgInput.min = '0';
  inProgInput.max = '50';
  inProgInput.value = String(state.wipLimits.IN_PROGRESS);
  inProgInput.disabled = !canConfigWip;
  f1.append(l1, inProgInput);

  const f2 = document.createElement('label');
  f2.className = 'field';
  const l2 = document.createElement('span');
  l2.className = 'field-label';
  l2.textContent = 'Лимит для колонки Code Review';
  const revInput = document.createElement('input');
  revInput.type = 'number';
  revInput.className = 'input';
  revInput.min = '0';
  revInput.max = '50';
  revInput.value = String(state.wipLimits.CODE_REVIEW);
  revInput.disabled = !canConfigWip;
  f2.append(l2, revInput);

  /* Размещение кнопок на форме страницы: [Primary] [Secondary] слева */
  const actions = document.createElement('div');
  actions.className = 'actions-page';

  const saveBtn = document.createElement('button');
  saveBtn.type = 'submit';
  saveBtn.className = 'btn btn-primary';
  saveBtn.disabled = !canConfigWip;
  const saveTxt = document.createElement('span');
  saveTxt.textContent = 'Сохранить лимиты';
  saveBtn.append(saveTxt, createIcon('check', 16));

  const resetBtn = document.createElement('button');
  resetBtn.type = 'button';
  resetBtn.className = 'btn btn-secondary';
  const resetTxt = document.createElement('span');
  resetTxt.textContent = 'Сбросить демо-данные';
  resetBtn.append(resetTxt, createIcon('rotateCcw', 16));
  resetBtn.addEventListener('click', onResetDemo);

  actions.append(saveBtn);
  if (state.features?.allowDemoSwitch !== false) {
    actions.append(resetBtn);
  }
  form.append(f1, f2, actions);

  form.addEventListener('submit', (e) => {
    e.preventDefault();
    onSaveWip(inProgInput.value, revInput.value);
  });

  wipPanel.append(wipHead, wipHint, form);
  grid.appendChild(wipPanel);

  /* Правая колонка: Журнал аудита */
  const auditPanel = document.createElement('div');
  auditPanel.className = 'panel';
  const auditHead = document.createElement('h2');
  auditHead.textContent = 'Журнал событий (Audit Log)';
  const auditHint = document.createElement('p');
  auditHint.className = 'field-hint';
  auditHint.textContent = 'Формат, совместимый с application.log: переходы статусов, RBAC и Worklog.';

  const list = document.createElement('div');
  list.className = 'audit-list';
  for (const line of state.auditLog) {
    const row = document.createElement('div');
    row.className = 'audit-entry';
    row.textContent = line;
    list.appendChild(row);
  }
  auditPanel.append(auditHead, auditHint, list);
  grid.appendChild(auditPanel);

  return grid;
}

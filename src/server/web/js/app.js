/* Главный контроллер TaskPulse Web UI */

import { renderAnalyticsView, renderSettingsView } from './analytics.js';
import {
  applyTaskFilters,
  buildFilterToolbar,
  getRolePolicy,
  renderBacklogTable,
  renderKanbanBoard,
} from './board.js';
import { createIcon } from './icons.js';
import { initCreateModal, initDetailModal, showToast } from './modals.js';
import { store } from './store.js';

const NAV_ITEMS = [
  { id: 'board', label: 'Доска Kanban', icon: 'kanban' },
  { id: 'backlog', label: 'Бэклог и поиск', icon: 'list' },
  { id: 'analytics', label: 'Аналитика спринта', icon: 'chart' },
  { id: 'settings', label: 'Настройки и аудит', icon: 'sliders' },
];

const VIEW_HEADERS = {
  board: ['Доска Kanban', 'Управление статусами задач и контроль WIP-лимитов колонок.'],
  backlog: ['Бэклог и поиск', 'Единый реестр задач спринта с фильтрацией и оценкой времени.'],
  analytics: ['Аналитика спринта', 'График сгорания Burndown и табель трудозатрат команды.'],
  settings: ['Настройки и аудит', 'Конфигурация ограничений WIP и журнал событий безопасности.'],
};

let currentView = 'board';
let filters = { query: '', priority: 'ALL', assigneeId: 'ALL' };

/* Инициализация логотипа и кнопок иконок */
function mountBrandIcons() {
  document.getElementById('desktopBrandMark').appendChild(createIcon('brand', 18));
  document.getElementById('mobileBrandMark').appendChild(createIcon('brand', 18));

  const submitCreateBtn = document.getElementById('submitCreateBtn');
  submitCreateBtn.appendChild(createIcon('plus', 16));
  const submitWorklogBtn = document.getElementById('submitWorklogBtn');
  submitWorklogBtn.appendChild(createIcon('clock', 16));
  const deleteBtn = document.getElementById('deleteTaskBtn');
  deleteBtn.appendChild(createIcon('trash', 16));
}

const createModal = initCreateModal({
  getState: () => store.state,
  onCreate: async (payload) => {
    const res = await store.createTicket(payload);
    if (res.ok) {
      showToast(`Задача ${res.task.issueKey} создана в бэклог`);
    }
    return res;
  },
});

const detailModal = initDetailModal({
  getState: () => store.state,
  canMutate: () => getRolePolicy(store.getCurrentUser()).canMutate,
  onMove: async (taskId, status) => {
    const res = await store.moveTicket(taskId, status);
    if (!res.ok) {
      showToast(res.message, { variant: 'danger' });
      return;
    }
    if (!res.unchanged) {
      showToast(`Статус ${res.task.issueKey} обновлён: ${status}`);
    }
  },
  onAssign: async (taskId, userId) => {
    const res = await store.assignTicket(taskId, userId);
    if (!res.ok) {
      showToast(res.message, { variant: 'danger' });
      return;
    }
    showToast(`Исполнитель задачи ${res.task.issueKey} обновлён`);
  },
  onLogWork: async (taskId, minutes, comment) => {
    const res = await store.logWork(taskId, minutes, comment);
    if (!res.ok) {
      showToast(res.message, { variant: 'danger' });
      return false;
    }
    showToast(`Списано +${res.worklog.durationMinutes} мин для ${res.task.issueKey}`);
    return true;
  },
  onDelete: async (taskId) => {
    const res = await store.deleteTicketWithUndo(taskId);
    if (!res.ok) {
      showToast(res.message, { variant: 'danger' });
      return;
    }
    showToast(`Задача ${res.task.issueKey} удалена`, {
      variant: 'danger',
      undoLabel: 'Отменить удаление',
      onUndo: async () => {
        const restored = await store.restoreDeletedTicket();
        if (restored.ok) {
          showToast(`Задача ${restored.task.issueKey} восстановлена`);
        }
      },
    });
  },
});

function renderSidebar(state) {
  const navList = document.getElementById('navList');
  navList.replaceChildren();

  for (const item of NAV_ITEMS) {
    const btn = document.createElement('button');
    btn.type = 'button';
    btn.className = currentView === item.id ? 'nav-item is-active' : 'nav-item';

    const left = document.createElement('span');
    left.className = 'nav-item-label';
    left.appendChild(createIcon(item.icon, 16));
    const txt = document.createElement('span');
    txt.textContent = item.label;
    left.appendChild(txt);
    btn.appendChild(left);

    if (item.id === 'board' || item.id === 'backlog') {
      const cnt = document.createElement('span');
      cnt.className = 'nav-count';
      cnt.textContent = String(state.tasks.length);
      btn.appendChild(cnt);
    }

    btn.addEventListener('click', () => {
      if (currentView !== item.id) {
        filters = { query: '', priority: 'ALL', assigneeId: 'ALL' };
      }
      currentView = item.id;
      document.getElementById('sidebar').classList.remove('is-open');
      render();
    });
    navList.appendChild(btn);
  }

  const user = store.getCurrentUser();
  const policy = getRolePolicy(user);
  document.getElementById('sessionUserName').textContent = user.username;

  const badge = document.getElementById('sessionRoleBadge');
  badge.textContent = policy.label;
  badge.className = policy.canMutate ? 'badge badge-ok' : 'badge badge-warn';

  document.getElementById('sessionPermissionHint').textContent = policy.canMutate
    ? 'Полный доступ к созданию, переводам и списанию времени.'
    : 'Режим наблюдателя (только чтение). Изменения заблокированы.';

  const userSelect = document.getElementById('userSwitchSelect');
  userSelect.replaceChildren();
  for (const u of state.users) {
    const opt = document.createElement('option');
    opt.value = u.id;
    opt.textContent = `${u.username} · ${u.role.replace('_', ' ')}`;
    if (u.id === user.id) opt.selected = true;
    userSelect.appendChild(opt);
  }
}

function render() {
  const state = store.state;
  const user = store.getCurrentUser();
  const policy = getRolePolicy(user);

  renderSidebar(state);

  const [title, subtitle] = VIEW_HEADERS[currentView];
  document.getElementById('pageTitle').textContent = title;
  document.getElementById('pageSubtitle').textContent = subtitle;

  /* Единственная Primary CTA в шапке на рабочих представлениях (на Настройках Primary в форме) */
  const primarySlot = document.getElementById('pagePrimarySlot');
  primarySlot.replaceChildren();
  if (currentView === 'board' || currentView === 'backlog') {
    const createBtn = document.createElement('button');
    createBtn.type = 'button';
    createBtn.className = 'btn btn-primary';
    createBtn.id = 'openCreateTaskBtn';
    createBtn.disabled = !policy.canMutate;
    const lbl = document.createElement('span');
    lbl.textContent = 'Создать задачу';
    createBtn.append(lbl, createIcon('plus', 16));
    createBtn.addEventListener('click', () => createModal.open());
    primarySlot.appendChild(createBtn);
  }

  /* Баннер только чтения при роли OBSERVER */
  const noticeHost = document.getElementById('observerNoticeHost');
  noticeHost.replaceChildren();
  if (!policy.canMutate) {
    const banner = document.createElement('div');
    banner.className = 'readonly-banner';
    banner.appendChild(createIcon('shield', 16));
    const txt = document.createElement('span');
    txt.textContent =
      'Вы просматриваете доску в роли Observer (только чтение). Переключите профиль слева для редактирования.';
    banner.appendChild(txt);
    noticeHost.appendChild(banner);
  }

  const host = document.getElementById('viewContent');

  if (currentView === 'board' || currentView === 'backlog') {
    let toolbarHost = host.querySelector('#filterToolbarHost');
    let viewBody = host.querySelector('#listOrBoardHost');
    if (!toolbarHost || !viewBody) {
      host.replaceChildren();
      toolbarHost = document.createElement('div');
      toolbarHost.id = 'filterToolbarHost';
      viewBody = document.createElement('div');
      viewBody.id = 'listOrBoardHost';
      viewBody.style.marginTop = '24px';
      host.append(toolbarHost, viewBody);
      toolbarHost.appendChild(
        buildFilterToolbar(filters, state.users, (nextFilters) => {
          filters = nextFilters;
          renderFilteredOnly();
        })
      );
    }

    function renderFilteredOnly() {
      const latestState = store.state;
      const latestPolicy = getRolePolicy(store.getCurrentUser());
      const filtered = applyTaskFilters(latestState.tasks, filters);
      viewBody.replaceChildren();
      if (currentView === 'board') {
        viewBody.appendChild(
          renderKanbanBoard({
            state: latestState,
            filteredTasks: filtered,
            canMutate: latestPolicy.canMutate,
            onOpenTask: (id) => detailModal.open(id),
            onMoveTask: async (taskId, targetStatus) => {
              const res = await store.moveTicket(taskId, targetStatus);
              if (!res.ok) {
                showToast(res.message, { variant: 'danger' });
                return;
              }
              if (!res.unchanged) {
                showToast(`Задача ${res.task.issueKey} перемещена в ${targetStatus}`);
              }
            },
          })
        );
      } else {
        viewBody.appendChild(
          renderBacklogTable({
            state: latestState,
            filteredTasks: filtered,
            onOpenTask: (id) => detailModal.open(id),
          })
        );
      }
    }

    renderFilteredOnly();
  } else if (currentView === 'analytics') {
    host.replaceChildren();
    host.appendChild(renderAnalyticsView(state));
  } else {
    host.replaceChildren();
    host.appendChild(
      renderSettingsView({
        state,
        canConfigWip: policy.canConfigWip,
        onSaveWip: async (inProg, rev) => {
          const res = await store.setWipLimits(inProg, rev);
          if (!res.ok) {
            showToast(res.message, { variant: 'danger' });
            return;
          }
          showToast('WIP-лимиты успешно сохранены');
        },
        onResetDemo: async () => {
          await store.resetDemo();
          showToast('Демонстрационные данные восстановлены');
        },
      })
    );
  }

  detailModal.refresh();
}

/* Обработчики глобальных контролов */
document.getElementById('userSwitchSelect').addEventListener('change', async (e) => {
  const res = await store.switchUser(e.target.value);
  if (res.ok) {
    showToast(`Активный сеанс: ${res.user.username} (${res.user.role})`);
  }
});

document.getElementById('mobileMenuBtn').addEventListener('click', () => {
  document.getElementById('sidebar').classList.toggle('is-open');
});

window.addEventListener('keydown', (e) => {
  if (e.key === 'Escape') {
    document.getElementById('createModalBackdrop').hidden = true;
    document.getElementById('detailModalBackdrop').hidden = true;
    document.getElementById('sidebar').classList.remove('is-open');
  }
});

async function bootstrap() {
  mountBrandIcons();
  store.subscribe(render);
  await store.init();
  render();
}

bootstrap();

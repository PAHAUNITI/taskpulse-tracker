/* Главный контроллер TaskPulse Web UI */

import { renderAnalyticsView, renderSettingsView } from './analytics.js?v=1.1.0';
import { initAuthOverlay, initSprintModal } from './auth_ui.js?v=1.1.0';
import {
  applyTaskFilters,
  buildFilterToolbar,
  getRolePolicy,
  renderBacklogTable,
  renderKanbanBoard,
} from './board.js?v=1.1.0';
import { renderChatView, renderNotesView } from './collab_views.js?v=1.1.0';
import { createIcon } from './icons.js?v=1.1.0';
import { initCreateModal, initDetailModal, showToast } from './modals.js?v=1.1.0';
import { store } from './store.js?v=1.1.0';

const NAV_ITEMS = [
  { id: 'board', label: 'Доска Kanban', icon: 'kanban' },
  { id: 'backlog', label: 'Бэклог и поиск', icon: 'list' },
  { id: 'chats', label: 'Чаты команды', icon: 'chat' },
  { id: 'notes', label: 'Мои заметки', icon: 'note' },
  { id: 'analytics', label: 'Аналитика спринта', icon: 'chart' },
  { id: 'settings', label: 'Команда и настройки', icon: 'sliders' },
];

const VIEW_HEADERS = {
  board: ['Доска Kanban', 'Управление статусами задач, обсуждения, файлы и контроль WIP-лимитов.'],
  backlog: ['Бэклог и поиск', 'Единый реестр задач выбранного спринта с фильтрацией и оценкой.'],
  chats: ['Чаты команды', 'Общий командный канал и приватные личные диалоги (1-на-1) в реальном времени.'],
  notes: ['Мои заметки', 'Личные черновики, ссылки и чек-листы (видны только вам).'],
  analytics: ['Аналитика спринта', 'График сгорания Burndown и табель трудозатрат команды.'],
  settings: ['Команда и настройки', 'Управление ролями участников (RBAC), лимитами WIP и аудит-логом.'],
};

let currentView = 'board';
let filters = { query: '', priority: 'ALL', assigneeId: 'ALL' };
let activeChatChannel = 'general';
let activeChatRecipientId = '';
let chatMessages = [];
let activeNoteId = null;

function mountBrandIcons() {
  document.getElementById('desktopBrandMark').appendChild(createIcon('brand', 18));
  document.getElementById('mobileBrandMark').appendChild(createIcon('brand', 18));
  document.getElementById('submitCreateBtn').appendChild(createIcon('plus', 16));
  document.getElementById('submitWorklogBtn').appendChild(createIcon('clock', 16));
  document.getElementById('deleteTaskBtn').appendChild(createIcon('trash', 16));
}

const authUi = initAuthOverlay({
  onLogin: async (username, password) => {
    const res = await store.loginUser(username, password);
    if (res.ok) showToast(`Вы вошли как ${res.user.fullName} (@${res.user.username})`);
    return res;
  },
  onRegister: async (payload) => {
    const res = await store.registerUser(payload);
    if (res.ok) showToast(`Аккаунт @${res.user.username} зарегистрирован (${res.user.role})`);
    return res;
  },
  onQuickSwitch: async (userId) => {
    const res = await store.switchUser(userId);
    if (res.ok) showToast(`Активный профиль: ${res.user.username} (${res.user.role})`);
    return res;
  },
});

const sprintModal = initSprintModal({
  onCreateSprint: async (payload) => {
    const res = await store.createSprint(payload);
    if (res.ok) showToast(`Спринт «${res.sprint.name}» запущен`);
    return res;
  },
});

const createModal = initCreateModal({
  getState: () => store.state,
  onCreate: async (payload) => {
    const res = await store.createTicket(payload);
    if (res.ok) showToast(`Задача ${res.task.issueKey} создана в бэклог`);
    return res;
  },
});

const detailModal = initDetailModal({
  getState: () => store.state,
  getCurrentUser: () => store.getCurrentUser(),
  canMutate: () => getRolePolicy(store.getCurrentUser()).canMutate,
  onMove: async (taskId, status) => {
    const res = await store.moveTicket(taskId, status);
    if (!res.ok) return showToast(res.message, { variant: 'danger' });
    if (!res.unchanged) showToast(`Статус ${res.task.issueKey} обновлён: ${status}`);
  },
  onAssign: async (taskId, userId) => {
    const res = await store.assignTicket(taskId, userId);
    if (!res.ok) return showToast(res.message, { variant: 'danger' });
    showToast(`Исполнитель задачи ${res.task.issueKey} обновлён`);
  },
  onClaim: async (taskId) => {
    const res = await store.claimTicket(taskId);
    if (!res.ok) return showToast(res.message, { variant: 'danger' });
    showToast(`Задача ${res.task.issueKey} закреплена за вами`);
  },
  onChangeSprint: async (taskId, sprintId) => {
    const res = await store.assignTaskSprint(taskId, sprintId);
    if (!res.ok) return showToast(res.message, { variant: 'danger' });
    showToast('Спринт задачи обновлён');
  },
  onAddComment: async (taskId, body) => {
    const res = await store.addComment(taskId, body);
    if (!res.ok) {
      showToast(res.message, { variant: 'danger' });
      return false;
    }
    showToast('Комментарий добавлен');
    return true;
  },
  onDeleteComment: async (taskId, cid) => {
    const res = await store.deleteComment(taskId, cid);
    if (!res.ok) showToast(res.message, { variant: 'danger' });
  },
  onUploadFile: async (taskId, file) => {
    const res = await store.uploadAttachment(taskId, file);
    if (!res.ok) {
      showToast(res.message, { variant: 'danger' });
      return false;
    }
    showToast(`Файл «${res.attachment.originalName}» прикреплён`);
    return true;
  },
  onDeleteFile: async (attId) => {
    const res = await store.deleteAttachment(attId);
    if (!res.ok) showToast(res.message, { variant: 'danger' });
    else showToast('Вложение удалено');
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
    if (!res.ok) return showToast(res.message, { variant: 'danger' });
    showToast(`Задача ${res.task.issueKey} удалена`, {
      variant: 'danger',
      undoLabel: 'Отменить удаление',
      onUndo: async () => {
        const restored = await store.restoreDeletedTicket();
        if (restored.ok) showToast(`Задача ${restored.task.issueKey} восстановлена`);
      },
    });
  },
});

async function loadActiveChat() {
  if (!store.isServerMode || store.needsAuth) return;
  const res = await store.fetchChatMessages(activeChatChannel, activeChatRecipientId);
  if (res.ok) {
    activeChatChannel = res.channel;
    chatMessages = res.messages || [];
    if (currentView === 'chats') render();
  }
}

function renderSidebar(state) {
  const navList = document.getElementById('navList');
  navList.replaceChildren();
  const visibleTasks = applyTaskFilters(state.tasks, { ...filters, query: '', priority: 'ALL', assigneeId: 'ALL', sprintId: store.selectedSprintId });

  for (const item of NAV_ITEMS) {
    const btn = document.createElement('button');
    btn.type = 'button';
    btn.className = currentView === item.id ? 'nav-item is-active' : 'nav-item';

    const left = document.createElement('span');
    left.className = 'nav-item-label';
    left.append(createIcon(item.icon, 16), Object.assign(document.createElement('span'), { textContent: item.label }));
    btn.appendChild(left);

    if (item.id === 'board' || item.id === 'backlog') {
      const cnt = document.createElement('span');
      cnt.className = 'nav-count';
      cnt.textContent = String(visibleTasks.length);
      btn.appendChild(cnt);
    } else if (item.id === 'notes' && (state.personalNotes || []).length > 0) {
      const cnt = document.createElement('span');
      cnt.className = 'nav-count';
      cnt.textContent = String(state.personalNotes.length);
      btn.appendChild(cnt);
    }

    btn.addEventListener('click', () => {
      if (currentView !== item.id) filters = { query: '', priority: 'ALL', assigneeId: 'ALL' };
      currentView = item.id;
      document.getElementById('sidebar').classList.remove('is-open');
      if (currentView === 'chats') loadActiveChat();
      else render();
    });
    navList.appendChild(btn);
  }

  /* Спринты */
  const sprintTag = document.getElementById('sidebarSprintTag');
  const activeSpr = (state.sprints || []).find((s) => s.id === store.selectedSprintId);
  sprintTag.textContent = activeSpr ? `v1.0.0 · ${activeSpr.name}` : 'v1.0.0 · Все спринты';

  const sprintSelect = document.getElementById('sprintSelect');
  sprintSelect.replaceChildren();
  for (const s of state.sprints || []) {
    const opt = document.createElement('option');
    opt.value = s.id;
    opt.textContent = s.status === 'ACTIVE' ? `${s.name} (Активный)` : s.name;
    if (store.selectedSprintId === s.id) opt.selected = true;
    sprintSelect.appendChild(opt);
  }
  const allOpt = document.createElement('option');
  allOpt.value = 'ALL';
  allOpt.textContent = 'Все задачи / спринты';
  if (store.selectedSprintId === 'ALL') allOpt.selected = true;
  sprintSelect.appendChild(allOpt);

  const user = store.getCurrentUser();
  const policy = getRolePolicy(user);
  document.getElementById('openSprintModalBtn').hidden = !policy.canConfigWip;
  document.getElementById('sessionUserName').textContent = user.id ? `${user.fullName} (@${user.username})` : 'Не авторизован';
  document.getElementById('realtimeDot').className = store.isOnlineConnected() ? 'online-dot is-online' : 'online-dot';

  const badge = document.getElementById('sessionRoleBadge');
  badge.textContent = user.id ? policy.label : 'GUEST';
  badge.className = policy.canMutate && user.id ? 'badge badge-ok' : 'badge badge-warn';
  document.getElementById('sessionPermissionHint').textContent = !user.id
    ? 'Войдите или зарегистрируйтесь для работы с командой.'
    : policy.canMutate
      ? 'Доступна работа с задачами, комментариями, файлами и чатами.'
      : 'Режим наблюдателя (только чтение задач).';

  const allowDemo = state.features?.allowDemoSwitch !== false;
  document.getElementById('demoSwitchContainer').hidden = !allowDemo;
  const userSelect = document.getElementById('userSwitchSelect');
  userSelect.replaceChildren();
  for (const u of state.users) {
    const opt = document.createElement('option');
    opt.value = u.id;
    opt.textContent = `${u.username} · ${u.role.replace('_', ' ')}`;
    if (u.id === user.id) opt.selected = true;
    userSelect.appendChild(opt);
  }
  document.getElementById('logoutBtn').hidden = !store.isServerMode || !user.id;
}

function render() {
  const state = store.state;
  const user = store.getCurrentUser();
  const policy = getRolePolicy(user);

  authUi.sync({
    visible: store.needsAuth,
    allowClose: Boolean(user.id),
    state,
    features: store.authFeatures || state.features,
  });

  renderSidebar(state);

  const [title, subtitle] = VIEW_HEADERS[currentView];
  document.getElementById('pageTitle').textContent = title;
  document.getElementById('pageSubtitle').textContent = subtitle;

  const primarySlot = document.getElementById('pagePrimarySlot');
  primarySlot.replaceChildren();
  if (currentView === 'board' || currentView === 'backlog') {
    const createBtn = document.createElement('button');
    createBtn.type = 'button';
    createBtn.className = 'btn btn-primary';
    createBtn.id = 'openCreateTaskBtn';
    createBtn.disabled = !policy.canMutate || !user.id;
    createBtn.append(Object.assign(document.createElement('span'), { textContent: 'Создать задачу' }), createIcon('plus', 16));
    createBtn.addEventListener('click', () => createModal.open());
    primarySlot.appendChild(createBtn);
  }

  const noticeHost = document.getElementById('observerNoticeHost');
  noticeHost.replaceChildren();
  if (user.id && !policy.canMutate) {
    const banner = document.createElement('div');
    banner.className = 'readonly-banner';
    banner.append(createIcon('shield', 16), Object.assign(document.createElement('span'), { textContent: 'Вы просматриваете доску в роли Observer (только чтение).' }));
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
      const latest = store.state;
      const latestPolicy = getRolePolicy(store.getCurrentUser());
      const filtered = applyTaskFilters(latest.tasks, { ...filters, sprintId: store.selectedSprintId });
      viewBody.replaceChildren();
      if (currentView === 'board') {
        viewBody.appendChild(
          renderKanbanBoard({
            state: latest,
            filteredTasks: filtered,
            canMutate: latestPolicy.canMutate && Boolean(store.getCurrentUser().id),
            onOpenTask: (id) => detailModal.open(id),
            onMoveTask: async (taskId, targetStatus) => {
              const res = await store.moveTicket(taskId, targetStatus);
              if (!res.ok) return showToast(res.message, { variant: 'danger' });
              if (!res.unchanged) showToast(`Задача ${res.task.issueKey} перемещена в ${targetStatus}`);
            },
          })
        );
      } else {
        viewBody.appendChild(
          renderBacklogTable({ state: latest, filteredTasks: filtered, onOpenTask: (id) => detailModal.open(id) })
        );
      }
    }
    renderFilteredOnly();
  } else if (currentView === 'chats') {
    host.replaceChildren();
    host.appendChild(
      renderChatView({
        state,
        currentUser: user,
        activeChannel: activeChatChannel,
        activeRecipientId: activeChatRecipientId,
        messages: chatMessages,
        onSelectChannel: (ch, recId) => {
          activeChatChannel = ch;
          activeChatRecipientId = recId;
          loadActiveChat();
        },
        onSendMessage: async (text) => {
          const res = await store.sendChatMessage(activeChatChannel, activeChatRecipientId, text);
          if (!res.ok) {
            showToast(res.message, { variant: 'danger' });
            return false;
          }
          if (res.message && !chatMessages.some((m) => m.id === res.message.id)) {
            chatMessages = [...chatMessages, res.message];
            render();
          }
          return true;
        },
      })
    );
  } else if (currentView === 'notes') {
    host.replaceChildren();
    host.appendChild(
      renderNotesView({
        notes: state.personalNotes || [],
        activeNoteId,
        onSelectNote: (id) => {
          activeNoteId = id;
          render();
        },
        onNewNote: () => {
          activeNoteId = null;
          render();
        },
        onSaveNote: async (payload) => {
          const res = await store.upsertNote(payload);
          if (!res.ok) return showToast(res.message, { variant: 'danger' });
          activeNoteId = res.note?.id || null;
          showToast('Заметка сохранена');
          render();
        },
        onDeleteNote: async (id) => {
          const res = await store.deleteNote(id);
          if (!res.ok) return showToast(res.message, { variant: 'danger' });
          activeNoteId = null;
          showToast('Заметка удалена');
          render();
        },
      })
    );
  } else if (currentView === 'analytics') {
    host.replaceChildren();
    host.appendChild(renderAnalyticsView(state, store.selectedSprintId));
  } else {
    host.replaceChildren();
    host.appendChild(
      renderSettingsView({
        state,
        currentUser: user,
        canConfigWip: policy.canConfigWip,
        onSaveWip: async (inProg, rev) => {
          const res = await store.setWipLimits(inProg, rev);
          if (!res.ok) return showToast(res.message, { variant: 'danger' });
          showToast('WIP-лимиты успешно сохранены');
        },
        onResetDemo: async () => {
          await store.resetDemo();
          showToast('Демонстрационные данные восстановлены');
        },
        onChangeRole: async (uid, role) => {
          const res = await store.updateUserRole(uid, role);
          if (!res.ok) return showToast(res.message, { variant: 'danger' });
          showToast(`Роль пользователя @${res.user.username} обновлена: ${res.user.role}`);
        },
      })
    );
  }

  detailModal.refresh();
}

/* Глобальные обработчики */
document.getElementById('userSwitchSelect').addEventListener('change', async (e) => {
  const res = await store.switchUser(e.target.value);
  if (res.ok) showToast(`Активный профиль: ${res.user.username} (${res.user.role})`);
});

document.getElementById('sprintSelect').addEventListener('change', (e) => {
  store.setSelectedSprint(e.target.value);
});

document.getElementById('openSprintModalBtn').addEventListener('click', () => sprintModal.open());
document.getElementById('openAuthBtn').addEventListener('click', () => authUi.open('login', Boolean(store.getCurrentUser().id)));
document.getElementById('logoutBtn').addEventListener('click', async () => {
  await store.logoutUser();
  showToast('Вы вышли из аккаунта');
});
document.getElementById('mobileMenuBtn').addEventListener('click', () => {
  document.getElementById('sidebar').classList.toggle('is-open');
});

window.addEventListener('keydown', (e) => {
  if (e.key === 'Escape') {
    document.getElementById('createModalBackdrop').hidden = true;
    document.getElementById('detailModalBackdrop').hidden = true;
    document.getElementById('sprintModalBackdrop').hidden = true;
    document.getElementById('sidebar').classList.remove('is-open');
  }
});

async function bootstrap() {
  mountBrandIcons();
  store.subscribe(render);
  store.onRealtime((msg) => {
    if (msg.event === 'chat_message' && msg.data) {
      const m = msg.data;
      if (currentView === 'chats' && m.channel === activeChatChannel) {
        if (!chatMessages.some((x) => x.id === m.id)) {
          chatMessages = [...chatMessages, m];
          render();
        }
      } else if (m.senderId !== store.getCurrentUser().id) {
        const sender = store.state.users.find((u) => u.id === m.senderId);
        showToast(`Новое сообщение от @${sender?.username || 'коллеги'}`);
      }
    }
  });
  await store.init();
  render();
}

bootstrap();

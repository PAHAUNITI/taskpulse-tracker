/* Экран «Чаты команды» (общий канал + ЛС 1-на-1), «Мои заметки» и «Команда / роли» */

import { createIcon } from './icons.js?v=1.1.0';

export function renderChatView({
  state,
  currentUser,
  activeChannel,
  activeRecipientId,
  messages,
  onSelectChannel,
  onSendMessage,
}) {
  const layout = document.createElement('div');
  layout.className = 'chat-layout';

  /* Левая панель: #Общий канал + список коллег с онлайн-статусом */
  const sidebar = document.createElement('div');
  sidebar.className = 'chat-channels';

  const chLbl = document.createElement('span');
  chLbl.className = 'field-label';
  chLbl.textContent = 'Канал команды';
  sidebar.appendChild(chLbl);

  const generalBtn = document.createElement('button');
  generalBtn.type = 'button';
  generalBtn.className = activeChannel === 'general' ? 'channel-btn is-active' : 'channel-btn';
  const genLeft = document.createElement('span');
  genLeft.className = 'channel-name-wrap';
  genLeft.appendChild(createIcon('chat', 15));
  const genTxt = document.createElement('span');
  genTxt.textContent = '# Общий чат команды';
  genLeft.appendChild(genTxt);
  generalBtn.appendChild(genLeft);
  generalBtn.addEventListener('click', () => onSelectChannel('general', ''));
  sidebar.appendChild(generalBtn);

  const dmLbl = document.createElement('span');
  dmLbl.className = 'field-label';
  dmLbl.style.marginTop = '12px';
  dmLbl.textContent = 'Личные сообщения (1-на-1)';
  sidebar.appendChild(dmLbl);

  const onlineSet = new Set(state.onlineUserIds || []);
  for (const u of state.users) {
    if (u.id === currentUser.id) continue;
    const btn = document.createElement('button');
    btn.type = 'button';
    btn.className = activeRecipientId === u.id ? 'channel-btn is-active' : 'channel-btn';

    const left = document.createElement('span');
    left.className = 'channel-name-wrap';
    const dot = document.createElement('span');
    dot.className = onlineSet.has(u.id) ? 'online-dot is-online' : 'online-dot';
    dot.title = onlineSet.has(u.id) ? 'В сети' : 'Не в сети';
    const nameSpan = document.createElement('span');
    nameSpan.textContent = `${u.fullName} (@${u.username})`;
    left.append(dot, nameSpan);

    const roleHint = document.createElement('span');
    roleHint.className = 'task-key';
    roleHint.textContent = u.role.replace('_', ' ');

    btn.append(left, roleHint);
    btn.addEventListener('click', () => onSelectChannel('', u.id));
    sidebar.appendChild(btn);
  }

  /* Правая часть: заголовок чата, лента сообщений и форма отправки */
  const main = document.createElement('div');
  main.className = 'chat-main';

  const header = document.createElement('div');
  header.className = 'task-card-top';
  const titleEl = document.createElement('h2');
  const peer = state.users.find((u) => u.id === activeRecipientId);
  titleEl.textContent = peer ? `Личный диалог с ${peer.fullName} (@${peer.username})` : '# Общий чат команды';
  const hintEl = document.createElement('span');
  hintEl.className = 'field-hint';
  hintEl.textContent = peer ? 'Виден только вам двоим' : 'Доступен всем участникам';
  header.append(titleEl, hintEl);

  const msgBox = document.createElement('div');
  msgBox.className = 'chat-messages';
  msgBox.id = 'chatMessagesFeed';

  if (!messages.length) {
    const empty = document.createElement('div');
    empty.className = 'empty-state';
    empty.textContent = 'Сообщений пока нет. Напишите первым!';
    msgBox.appendChild(empty);
  } else {
    for (const m of messages) {
      const bubble = document.createElement('div');
      const mine = m.senderId === currentUser.id;
      bubble.className = mine ? 'chat-bubble is-mine' : 'chat-bubble';
      const sender = state.users.find((u) => u.id === m.senderId);
      const meta = document.createElement('div');
      meta.className = 'comment-meta';
      const tShort = (m.createdAt || '').slice(11, 16) || '';
      meta.textContent = `${sender ? sender.fullName : 'Система'} (@${sender?.username || 'sys'}) · ${tShort}`;
      const body = document.createElement('div');
      body.className = 'comment-body';
      body.textContent = m.body;
      bubble.append(meta, body);
      msgBox.appendChild(bubble);
    }
  }

  const form = document.createElement('form');
  form.className = 'chat-compose';
  const input = document.createElement('input');
  input.className = 'input';
  input.id = 'chatMessageInput';
  input.type = 'text';
  input.placeholder = peer ? `Написать @${peer.username}...` : 'Написать в общий чат команды...';
  input.required = true;

  const sendBtn = document.createElement('button');
  sendBtn.type = 'submit';
  sendBtn.className = 'btn btn-primary';
  sendBtn.id = 'chatSendBtn';
  const sendLbl = document.createElement('span');
  sendLbl.textContent = 'Отправить';
  sendBtn.append(sendLbl, createIcon('send', 15));

  form.append(input, sendBtn);
  form.addEventListener('submit', async (e) => {
    e.preventDefault();
    const txt = input.value.trim();
    if (!txt) return;
    const ok = await onSendMessage(txt);
    if (ok) input.value = '';
  });

  main.append(header, msgBox, form);
  layout.append(sidebar, main);
  requestAnimationFrame(() => {
    msgBox.scrollTop = msgBox.scrollHeight;
  });
  return layout;
}

export function renderNotesView({
  notes,
  activeNoteId,
  onSelectNote,
  onNewNote,
  onSaveNote,
  onDeleteNote,
}) {
  const layout = document.createElement('div');
  layout.className = 'notes-layout';

  const sidebar = document.createElement('div');
  sidebar.className = 'notes-sidebar';

  const newBtn = document.createElement('button');
  newBtn.type = 'button';
  newBtn.className = 'btn btn-primary';
  newBtn.id = 'newNoteBtn';
  const newLbl = document.createElement('span');
  newLbl.textContent = 'Новая заметка';
  newBtn.append(newLbl, createIcon('plus', 15));
  newBtn.addEventListener('click', onNewNote);
  sidebar.appendChild(newBtn);

  const listWrap = document.createElement('div');
  listWrap.className = 'form-stack';
  if (!notes.length) {
    const empty = document.createElement('p');
    empty.className = 'field-hint';
    empty.textContent = 'У вас пока нет личных заметок.';
    listWrap.appendChild(empty);
  } else {
    for (const n of notes) {
      const b = document.createElement('button');
      b.type = 'button';
      b.className = n.id === activeNoteId ? 'channel-btn is-active' : 'channel-btn';
      const titleSpan = document.createElement('span');
      titleSpan.textContent = n.title;
      b.appendChild(titleSpan);
      b.addEventListener('click', () => onSelectNote(n.id));
      listWrap.appendChild(b);
    }
  }
  sidebar.appendChild(listWrap);

  const editor = document.createElement('form');
  editor.className = 'notes-editor';
  const current = notes.find((n) => n.id === activeNoteId) || null;

  const h2 = document.createElement('h2');
  h2.textContent = current ? 'Редактирование заметки' : 'Новый черновик (виден только вам)';

  const fTitle = document.createElement('label');
  fTitle.className = 'field';
  const lTitle = document.createElement('span');
  lTitle.className = 'field-label';
  lTitle.textContent = 'Заголовок заметки';
  const titleIn = document.createElement('input');
  titleIn.className = 'input';
  titleIn.id = 'noteTitleInput';
  titleIn.required = true;
  titleIn.value = current ? current.title : '';
  titleIn.placeholder = 'Например, Чек-лист деплоя на Linux-сервер';
  fTitle.append(lTitle, titleIn);

  const fBody = document.createElement('label');
  fBody.className = 'field';
  const lBody = document.createElement('span');
  lBody.className = 'field-label';
  lBody.textContent = 'Текст заметки';
  const bodyIn = document.createElement('textarea');
  bodyIn.className = 'textarea';
  bodyIn.id = 'noteContentInput';
  bodyIn.value = current ? current.content : '';
  bodyIn.placeholder = 'Личные идеи, ссылки, фрагменты ТЗ или напоминания...';
  fBody.append(lBody, bodyIn);

  /* Кнопки слева по оси формы (Syzonenko) */
  const actions = document.createElement('div');
  actions.className = 'actions-page';
  const saveBtn = document.createElement('button');
  saveBtn.type = 'submit';
  saveBtn.className = 'btn btn-primary';
  saveBtn.id = 'saveNoteBtn';
  saveBtn.append(Object.assign(document.createElement('span'), { textContent: 'Сохранить заметку' }), createIcon('check', 15));
  actions.appendChild(saveBtn);

  if (current) {
    const delBtn = document.createElement('button');
    delBtn.type = 'button';
    delBtn.className = 'btn btn-danger';
    delBtn.id = 'deleteNoteBtn';
    delBtn.textContent = 'Удалить';
    delBtn.addEventListener('click', () => onDeleteNote(current.id));
    actions.appendChild(delBtn);
  }

  editor.append(h2, fTitle, fBody, actions);
  editor.addEventListener('submit', async (e) => {
    e.preventDefault();
    await onSaveNote({
      id: current ? current.id : null,
      title: titleIn.value,
      content: bodyIn.value,
    });
  });

  layout.append(sidebar, editor);
  return layout;
}

export function buildTeamRolePanel({ state, currentUser, canManageRoles, onChangeRole }) {
  const panel = document.createElement('div');
  panel.className = 'panel';
  panel.style.gridColumn = '1 / -1';

  const head = document.createElement('h2');
  head.textContent = 'Участники команды и управление доступом (RBAC)';
  const hint = document.createElement('p');
  hint.className = 'field-hint';
  hint.textContent =
    'Отображает онлайн-статус и роли пользователей. Менять роли может Team Lead или Administrator.';

  const wrap = document.createElement('div');
  wrap.className = 'data-table-wrap';
  const table = document.createElement('table');
  table.className = 'team-table';

  const thead = document.createElement('thead');
  const hr = document.createElement('tr');
  for (const col of ['Участник', 'Логин', 'Статус', 'Роль RBAC']) {
    const th = document.createElement('th');
    th.textContent = col;
    hr.appendChild(th);
  }
  thead.appendChild(hr);
  table.appendChild(thead);

  const onlineSet = new Set(state.onlineUserIds || []);
  const tbody = document.createElement('tbody');
  for (const u of state.users) {
    const tr = document.createElement('tr');
    const c1 = document.createElement('td');
    c1.textContent = u.fullName;
    const c2 = document.createElement('td');
    c2.className = 'task-key';
    c2.textContent = `@${u.username}`;

    const c3 = document.createElement('td');
    const wrapSt = document.createElement('span');
    wrapSt.className = 'channel-name-wrap';
    const dot = document.createElement('span');
    dot.className = onlineSet.has(u.id) ? 'online-dot is-online' : 'online-dot';
    const stTxt = document.createElement('span');
    stTxt.textContent = onlineSet.has(u.id) ? 'Онлайн' : 'Офлайн';
    wrapSt.append(dot, stTxt);
    c3.appendChild(wrapSt);

    const c4 = document.createElement('td');
    const isAdminRow = u.role === 'ADMINISTRATOR';
    const canEditThisRow = canManageRoles && !(currentUser.role === 'TEAM_LEAD' && isAdminRow);
    if (canEditThisRow) {
      const sel = document.createElement('select');
      sel.className = 'select';
      const roles = currentUser.role === 'ADMINISTRATOR'
        ? ['ADMINISTRATOR', 'TEAM_LEAD', 'DEVELOPER', 'OBSERVER']
        : ['TEAM_LEAD', 'DEVELOPER', 'OBSERVER'];
      for (const r of roles) {
        const opt = document.createElement('option');
        opt.value = r;
        opt.textContent = r;
        if (u.role === r) opt.selected = true;
        sel.appendChild(opt);
      }
      sel.addEventListener('change', (e) => onChangeRole(u.id, e.target.value));
      c4.appendChild(sel);
    } else {
      const badge = document.createElement('span');
      badge.className = 'badge';
      badge.textContent = u.role;
      c4.appendChild(badge);
    }

    tr.append(c1, c2, c3, c4);
    tbody.appendChild(tr);
  }
  table.appendChild(tbody);
  wrap.appendChild(table);
  panel.append(head, hint, wrap);
  return panel;
}

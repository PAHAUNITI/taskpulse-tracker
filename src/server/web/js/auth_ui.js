/* Контроллеры окна Входа/Регистрации (#authOverlay) и создания спринта (#sprintModalBackdrop) */

import { createIcon } from './icons.js?v=1.1.0';

export function initAuthOverlay({ onLogin, onRegister, onQuickSwitch }) {
  const overlay = document.getElementById('authOverlay');
  const closeBtn = document.getElementById('closeAuthOverlayBtn');
  const tabLoginBtn = document.getElementById('tabLoginBtn');
  const tabRegBtn = document.getElementById('tabRegisterBtn');
  const loginForm = document.getElementById('loginForm');
  const regForm = document.getElementById('registerForm');
  const loginErr = document.getElementById('loginFormError');
  const regErr = document.getElementById('registerFormError');
  const demoBox = document.getElementById('authDemoQuickBox');
  const demoSelect = document.getElementById('authDemoSelect');

  const showError = (box, text) => {
    box.replaceChildren(createIcon('alert', 14));
    const span = document.createElement('span');
    span.textContent = text;
    box.appendChild(span);
    box.hidden = false;
  };

  const switchTab = (mode) => {
    const isLogin = mode === 'login';
    tabLoginBtn.classList.toggle('is-active', isLogin);
    tabRegBtn.classList.toggle('is-active', !isLogin);
    loginForm.hidden = !isLogin;
    regForm.hidden = isLogin;
    loginErr.hidden = true;
    regErr.hidden = true;
  };

  tabLoginBtn.addEventListener('click', () => switchTab('login'));
  tabRegBtn.addEventListener('click', () => switchTab('register'));

  closeBtn.addEventListener('click', () => {
    overlay.hidden = true;
  });

  loginForm.addEventListener('submit', async (e) => {
    e.preventDefault();
    loginErr.hidden = true;
    const res = await onLogin(
      document.getElementById('loginUsernameInput').value,
      document.getElementById('loginPasswordInput').value
    );
    if (!res.ok) {
      showError(loginErr, res.message);
      return;
    }
    loginForm.reset();
    overlay.hidden = true;
  });

  regForm.addEventListener('submit', async (e) => {
    e.preventDefault();
    regErr.hidden = true;
    const res = await onRegister({
      username: document.getElementById('regUsernameInput').value,
      fullName: document.getElementById('regFullNameInput').value,
      email: document.getElementById('regEmailInput').value,
      password: document.getElementById('regPasswordInput').value,
      consentPd: Boolean(document.getElementById('regConsentCheck').checked),
    });
    if (!res.ok) {
      showError(regErr, res.message);
      return;
    }
    regForm.reset();
    overlay.hidden = true;
  });

  demoSelect.addEventListener('change', async (e) => {
    if (!e.target.value) return;
    await onQuickSwitch(e.target.value);
    overlay.hidden = true;
  });

  return {
    sync({ visible, allowClose, state, features }) {
      overlay.hidden = !visible;
      closeBtn.hidden = !allowClose;
      tabRegBtn.hidden = features?.publicRegister === false;
      const canDemo = Boolean(features?.allowDemoSwitch && state.users && state.users.length > 0);
      demoBox.hidden = !canDemo;
      if (canDemo) {
        demoSelect.replaceChildren();
        const ph = document.createElement('option');
        ph.value = '';
        ph.textContent = 'Выберите профиль для быстрого теста...';
        demoSelect.appendChild(ph);
        for (const u of state.users) {
          const opt = document.createElement('option');
          opt.value = u.id;
          opt.textContent = `${u.fullName} (@${u.username} · ${u.role})`;
          demoSelect.appendChild(opt);
        }
      }
    },
    open(mode = 'login', allowClose = true) {
      switchTab(mode);
      closeBtn.hidden = !allowClose;
      overlay.hidden = false;
    },
  };
}

export function initSprintModal({ onCreateSprint }) {
  const backdrop = document.getElementById('sprintModalBackdrop');
  const form = document.getElementById('createSprintForm');
  const nameIn = document.getElementById('sprintNameInput');
  const goalIn = document.getElementById('sprintGoalInput');
  const errBox = document.getElementById('sprintFormError');

  const close = () => {
    backdrop.hidden = true;
    errBox.hidden = true;
  };

  document.getElementById('closeSprintModalBtn').addEventListener('click', close);
  document.getElementById('cancelSprintBtn').addEventListener('click', close);
  backdrop.addEventListener('click', (e) => {
    if (e.target === backdrop) close();
  });

  form.addEventListener('submit', async (e) => {
    e.preventDefault();
    errBox.hidden = true;
    const res = await onCreateSprint({
      name: nameIn.value,
      goal: goalIn.value,
      activate: true,
    });
    if (!res.ok) {
      errBox.textContent = res.message;
      errBox.hidden = false;
      return;
    }
    form.reset();
    close();
  });

  return {
    open() {
      form.reset();
      errBox.hidden = true;
      backdrop.hidden = false;
      nameIn.focus();
    },
    close,
  };
}

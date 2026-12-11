# Развёртывание TaskPulse на собственном Linux-сервере

Инструкция описывает два проверенных способа запуска **TaskPulse** на Ubuntu 22.04 / Debian 12 для командной работы (с независимыми cookie-сессиями, SQLite, файловыми вложениями и WebSocket-чатами).

> **Важно про первого пользователя:** при запуске с флагом `--no-seed` (или `APP_ENV=production`) на пустой базе данных открывается экран регистрации. **Первый зарегистрированный аккаунт автоматически получает права `ADMINISTRATOR`**, все следующие аккаунты создаются с ролью `DEVELOPER`.

---

## Вариант 1. Запуск через Docker Compose (рекомендуется)

Контейнер собран под непривилегированным пользователем (`appuser`), хранит БД `taskpulse.db` и загруженные файлы в смонтированном томе `./data`.

```bash
git clone https://github.com/PAHAUNITI/taskpulse-tracker.git
cd taskpulse-tracker
mkdir -p data/uploads
docker compose up -d --build
docker compose logs -f taskpulse
```

Проверка работоспособности:
```bash
curl http://127.0.0.1:8000/api/health
```

---

## Вариант 2. Запуск напрямую через `.venv` + `systemd` + `Nginx`

1. Подготовьте пользователя, каталог и окружение:
```bash
sudo useradd -r -m -s /bin/bash taskpulse
sudo mkdir -p /opt/taskpulse-tracker/data/uploads
sudo git clone https://github.com/PAHAUNITI/taskpulse-tracker.git /opt/taskpulse-tracker
sudo chown -R taskpulse:taskpulse /opt/taskpulse-tracker

sudo -u taskpulse bash -c '
  cd /opt/taskpulse-tracker &&
  python3 -m venv .venv &&
  .venv/bin/pip install --upgrade pip &&
  .venv/bin/pip install -r requirements.txt
'
```

2. Подключите службу `systemd`:
```bash
sudo cp /opt/taskpulse-tracker/deploy/taskpulse.service /etc/systemd/system/taskpulse.service
sudo systemctl daemon-reload
sudo systemctl enable --now taskpulse
sudo systemctl status taskpulse
```

3. Настройте Nginx и HTTPS (WebSocket `/ws` обязателен для чатов и онлайн-статуса):
```bash
sudo cp /opt/taskpulse-tracker/deploy/nginx-taskpulse.conf /etc/nginx/sites-available/taskpulse
# Замените taskpulse.example.com на ваш домен или IP
sudo nano /etc/nginx/sites-available/taskpulse
sudo ln -s /etc/nginx/sites-available/taskpulse /etc/nginx/sites-enabled/taskpulse
sudo nginx -t && sudo systemctl reload nginx

# Для выпуска бесплатного TLS-сертификата (при наличии домена):
sudo certbot --nginx -d taskpulse.example.com
```

> **Примечание для HTTP без домена (по IP в локальной сети):** сервер автоматически определяет схему подключения (`https` / `X-Forwarded-Proto`) и включает атрибут `Secure` у cookie только при HTTPS, поэтому авторизация работает и по `http://<IP-сервера>:8000`; однако для работы команды через интернет рекомендуется настроить Nginx + TLS.

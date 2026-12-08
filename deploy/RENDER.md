# Бесплатный хостинг без ПК и без карты (Render)

> Hugging Face с 2026 года берёт деньги за Docker Spaces, поэтому вариант с HF
> больше не подходит. Рабочая бесплатная связка — **Render + Neon + пинг**.

| Что | Зачем | Стоимость |
| --- | --- | --- |
| **GitHub** (публичный репозиторий) | хранит код, Render забирает его оттуда | бесплатно |
| **Render** (Free Web Service) | запускает бота 24/7 | бесплатно, карта не нужна |
| **Neon** (PostgreSQL) | постоянная база (диск Render временный) | бесплатно |
| **UptimeRobot** (или cron-job.org) | пинг раз в 5 минут, чтобы Render не засыпал | бесплатно |

Бот работает через **webhook**: Telegram сам присылает каждое сообщение на
`https://<service>.onrender.com/webhook`, поэтому даже «уснувший» Render
просыпается от нового сообщения. Render находится за пределами РФ, VPN на
сервере не требуется.

## Что нужно от владельца бота

Аккаунты нельзя создать за него: регистрация требует его почту и капчу.
Дальше всё делает агент.

1. **GitHub** — https://github.com/signup (если аккаунта нет).
   Затем: Settings → Developer settings → Personal access tokens →
   **Tokens (classic)** → Generate new token → галочка **repo** → скопировать.
2. **Render** — https://dashboard.render.com/register (вход через GitHub).
   Затем: Account Settings → **API Keys** → Create API Key → скопировать.
3. **Neon** — https://neon.tech (вход через Google/GitHub) → Create project
   (регион Frankfurt) → **Connect** → скопировать строку подключения.
4. **UptimeRobot** — https://uptimerobot.com (после деплоя, когда появится URL).

Прислать агенту: токен GitHub, ключ Render API, строку Neon.

## Что делает агент

1. Создаёт публичный репозиторий `geo-guarant` и загружает код через GitHub API.
2. Создаёт Render Web Service (runtime Python, plan free, region Frankfurt,
   build `pip install -r requirements.txt`, start `python -m app`,
   health check `/health`).
3. Прописывает переменные окружения (токен бота, админы, база, аккаунт-гарант)
   через Render API — секреты не попадают в репозиторий.
4. Запускает деплой, ждёт в логах `Webhook server listening ...`.
5. Переносит базу `data/otc.db` в Neon (`scripts/migrate_to_postgres.py`).
6. Останавливает локального бота (иначе Telegram: `Conflict: terminated by
   other getUpdates request`).
7. Помогает добавить монитор в UptimeRobot на `https://<service>.onrender.com/health`.

## Ограничения бесплатного Render

- **0.1 CPU / 512 MB RAM** — для long polling хватает с запасом.
- **750 часов в месяц** на бесплатные сервисы. 24/7 — это 744 часа в месяце из
  31 дня, то есть впритык, но помещается.
- Без входящего трафика сервис **засыпает через 15 минут**. В webhook-режиме
  это не критично: новое сообщение в Telegram будит сервер, и бот отвечает
  через ~15–50 секунд. Пинг из UptimeRobot раз в 5 минут делает ответ
  мгновенным (необязательно, но желательно).
- **Диск временный**: после деплоя/рестарта файлы на нём теряются. Поэтому база
  в Neon, а не в SQLite.
- FSM (состояния диалогов) в памяти: рестарт Render сбрасывает незавершённые
  диалоги, сделки в базе при этом целы.
- Render может перезапустить сервис в любой момент — бот поднимется сам.

## Проверка

- Render → Logs: `Database is ready`, `Webhook server listening on 0.0.0.0:<port>`,
  `-> https://<service>.onrender.com/webhook`.
- `https://<service>.onrender.com/health` отдаёт `ok`.
- Бот отвечает на `/start`.
- Локальный бот остановлен.

## Обновление

Пуш в `main` → Render пересобирает и перезапускает автоматически.

## Если Render не подойдёт

Запасной вариант — Back4App Web Deployment (Free: 0.25 CPU / 256 MB, карта не
нужна, контейнер не засыпает). Требует тот же репозиторий GitHub.

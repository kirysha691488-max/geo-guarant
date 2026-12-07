# Деплой на VPS (работает без ПК и без VPN)

> Нужен вариант **совсем бесплатно и без банковской карты** — см.
> [RENDER.md](RENDER.md): GitHub + Render + Neon + пинг.

Бот использует long polling, поэтому ему нужен только сервер с доступом к
`api.telegram.org`. Сервер за пределами РФ → VPN не требуется, ПК можно выключать.

## 1. Что купить

Подойдёт самый дешёвый VPS (1 CPU / 1 GB RAM / 10 GB SSD), локация — **Германия,
Нидерланды, Финляндия, Турция и т.п.** (не РФ).

Варианты: Timeweb Cloud, Aeza, Hetzner, DigitalOcean, VDSina.
Ориентир по цене: 300–500 ₽/мес.

ОС: **Ubuntu 22.04 / 24.04**.

## 2. Что прислать мне

- IP сервера
- root-пароль (или SSH-ключ)

Дальше я сам: подключусь, установлю Docker, загружу проект, настрою `.env`
и запущу бота.

## 3. Если хочешь сделать сам

На сервере:

```bash
apt update && apt install -y docker.io docker-compose-plugin
mkdir -p /opt/geo-guarant && cd /opt/geo-guarant
# скопировать сюда файлы проекта (scp / FileZilla), кроме .venv и data
cp .env.example .env
nano .env   # BOT_TOKEN, ADMIN_IDS, BRAND_NAME, GIFT_ACCOUNT_USERNAME
docker compose -f docker-compose.vps.yml up -d --build
docker compose -f docker-compose.vps.yml logs -f
```

Важно: в `.env` на сервере должна быть строка

```
DATABASE_URL=sqlite+aiosqlite:///./data/otc.db
```

(в `.env.example` по умолчанию PostgreSQL — поменяй).

## 4. Обновление после правок

```bash
docker compose -f docker-compose.vps.yml up -d --build
```

База лежит в `./data/otc.db` и сохраняется между перезапусками — сделай бэкап
этого файла перед обновлением.

## 5. Автозапуск

`restart: unless-stopped` в compose уже включает автозапуск после перезагрузки
сервера. Проверить: `docker ps`.

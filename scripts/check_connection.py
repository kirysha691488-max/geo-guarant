"""Проверка связи с Telegram API и токена бота.

Запуск:
    py scripts/check_connection.py

Скрипт:
- проверяет TCP-доступность api.telegram.org:443;
- вызывает getMe через бота (с учётом PROXY_URL из .env);
- показывает Telegram ID людей, которые уже писали боту (удобно для ADMIN_IDS).
"""

from __future__ import annotations

import asyncio
import socket

from aiogram import Bot
from aiogram.client.session.aiohttp import AiohttpSession

from app.config import get_settings
from app.utils.proxy import mask_proxy_url


def tcp_ok(host: str = "api.telegram.org", port: int = 443, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except OSError:
        return False


async def main() -> None:
    settings = get_settings()
    print(f"PROXY_URL: {mask_proxy_url(settings.proxy_url)}")
    direct = tcp_ok()
    print(f"Прямое подключение к api.telegram.org:443: {'OK' if direct else 'НЕДОСТУПНО'}")

    if not direct and not settings.proxy_url:
        print()
        print("Telegram API заблокирован в этой сети.")
        print("Варианты: включить VPN (системный, TUN) или указать прокси в .env:")
        print("  PROXY_URL=socks5://user:pass@host:port")
        return

    session = AiohttpSession(proxy=settings.proxy_url or None)
    bot = Bot(settings.bot_token.get_secret_value(), session=session)
    try:
        me = await bot.get_me()
        print(f"Бот: {me.first_name} | @{me.username} | id={me.id}")

        try:
            updates = await bot.get_updates(limit=20, timeout=0)
        except Exception as exc:  # noqa: BLE001 - диагностика
            print(f"getUpdates недоступен: {exc}")
            print("(если бот уже запущен, это нормально — ID узнаешь из логов)")
            return

        seen: dict[int, str] = {}
        for update in updates:
            message = update.message or update.edited_message
            if message is None or message.from_user is None:
                continue
            user = message.from_user
            name = f"@{user.username}" if user.username else user.first_name
            seen[user.id] = name

        if seen:
            print("Писали боту (можно взять как ADMIN_IDS):")
            for user_id, name in seen.items():
                print(f"  {user_id}  {name}")
        else:
            print("Сообщений пока нет. Напиши боту /start и запусти скрипт снова.")
    finally:
        await bot.session.close()


if __name__ == "__main__":
    asyncio.run(main())

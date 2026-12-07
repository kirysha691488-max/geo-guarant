from __future__ import annotations

from aiogram import Bot

from app.config import get_settings


async def get_bot_username(bot: Bot) -> str:
    settings = get_settings()
    if settings.bot_username:
        return settings.bot_username.lstrip("@")
    me = await bot.get_me()
    return (me.username or "").lstrip("@")

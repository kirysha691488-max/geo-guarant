from __future__ import annotations

import logging
from typing import Any, Awaitable, Callable

from aiogram import BaseMiddleware
from aiogram.types import CallbackQuery, Message, TelegramObject
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from app.bot.i18n import Translator
from app.db.repositories import get_or_create_user

logger = logging.getLogger(__name__)


class AppContextMiddleware(BaseMiddleware):
    """Opens a DB session, loads/creates the user and injects the translator."""

    def __init__(
        self,
        session_factory: async_sessionmaker[AsyncSession],
        default_language: str = "ru",
    ) -> None:
        self.session_factory = session_factory
        self.default_language = default_language

    async def __call__(
        self,
        handler: Callable[[TelegramObject, dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: dict[str, Any],
    ) -> Any:
        async with self.session_factory() as session:
            data["session"] = session
            tg_user = data.get("event_from_user")

            if tg_user is not None and not tg_user.is_bot:
                user, _ = await get_or_create_user(session, tg_user, self.default_language)
                data["user"] = user
                data["t"] = Translator(user.language)

                if user.is_banned:
                    text = data["t"]("common.banned")
                    if isinstance(event, CallbackQuery):
                        await event.answer(text, show_alert=True)
                    elif isinstance(event, Message):
                        await event.answer(text)
                    await session.commit()
                    return None

            try:
                result = await handler(event, data)
                await session.commit()
                return result
            except Exception:
                await session.rollback()
                raise

from __future__ import annotations

import logging

from aiogram import Bot
from aiogram.exceptions import TelegramAPIError

from app.bot.i18n import Translator
from app.config import get_settings
from app.db.models import Deal, DealStatus, User

logger = logging.getLogger(__name__)


async def notify_user(bot: Bot, user: User | None, text: str) -> None:
    if user is None:
        return
    await notify_tg(bot, user.tg_id, text)


async def notify_tg(bot: Bot, tg_id: int, text: str) -> None:
    try:
        await bot.send_message(tg_id, text)
    except TelegramAPIError as exc:
        logger.debug("Failed to notify user %s: %s", tg_id, exc)


async def notify_admins(
    bot: Bot, text: str, exclude_tg_id: int | None = None
) -> None:
    for tg_id in get_settings().admins:
        if tg_id == exclude_tg_id:
            continue
        await notify_tg(bot, tg_id, text)


async def notify_status(
    bot: Bot,
    deal: Deal,
    status: DealStatus | None = None,
    exclude_tg_id: int | None = None,
) -> None:
    target = status or deal.status
    for user in (deal.buyer, deal.seller):
        if user is None or user.tg_id == exclude_tg_id:
            continue
        t = Translator(user.language)
        await notify_user(
            bot,
            user,
            t(
                "deal.notify_status",
                code=deal.code,
                status=t(f"status.{target.value}"),
            ),
        )


async def notify_joined(bot: Bot, deal: Deal, joined_user: User) -> None:
    role = deal.participant_role(joined_user.id)
    if role is None:
        return
    who = (
        f"@{joined_user.username}"
        if joined_user.username
        else f"ID {joined_user.tg_id}"
    )
    for user in (deal.buyer, deal.seller):
        if user is None or user.id == joined_user.id:
            continue
        t = Translator(user.language)
        await notify_user(
            bot,
            user,
            t(
                "deal.notify_joined",
                code=deal.code,
                role=t(f"role.{role.value}"),
                who=who,
            ),
        )

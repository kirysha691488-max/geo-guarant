from __future__ import annotations

import logging
from pathlib import Path

from aiogram.exceptions import TelegramBadRequest
from aiogram.types import (
    CallbackQuery,
    FSInputFile,
    InlineKeyboardMarkup,
    Message,
)

from app.config import get_settings

logger = logging.getLogger(__name__)

CAPTION_LIMIT = 1024


def _banner() -> FSInputFile | None:
    path = Path(get_settings().banner_path)
    if not path.is_absolute():
        path = Path.cwd() / path
    if path.is_file():
        return FSInputFile(str(path))
    return None


async def answer(
    callback: CallbackQuery, text: str | None = None, show_alert: bool = False
) -> None:
    """Answer a callback query, ignoring expired query errors."""
    try:
        await callback.answer(text, show_alert=show_alert)
    except TelegramBadRequest as exc:
        logger.debug("callback.answer failed (%s)", exc)


async def show(
    event: Message | CallbackQuery,
    text: str,
    keyboard: InlineKeyboardMarkup | None = None,
) -> None:
    """Render a screen, using the banner image when it is available."""
    banner = _banner()
    if banner is None or len(text) > CAPTION_LIMIT:
        await _show_text(event, text, keyboard)
        return
    await _show_photo(event, banner, text, keyboard)


async def _show_photo(
    event: Message | CallbackQuery,
    banner: FSInputFile,
    text: str,
    keyboard: InlineKeyboardMarkup | None,
) -> None:
    if isinstance(event, CallbackQuery):
        message = event.message
        if message is None:
            await event.bot.send_photo(
                event.from_user.id, banner, caption=text, reply_markup=keyboard
            )
            return

        if getattr(message, "photo", None):
            try:
                await message.edit_caption(caption=text, reply_markup=keyboard)
                return
            except TelegramBadRequest as exc:
                if "message is not modified" in str(exc).lower():
                    return
                logger.debug("edit_caption failed (%s), re-sending", exc)

        await _delete(message)
        await event.bot.send_photo(
            message.chat.id, banner, caption=text, reply_markup=keyboard
        )
        return

    await event.answer_photo(banner, caption=text, reply_markup=keyboard)


async def _show_text(
    event: Message | CallbackQuery,
    text: str,
    keyboard: InlineKeyboardMarkup | None,
) -> None:
    if isinstance(event, CallbackQuery):
        message = event.message
        if message is None:
            await event.bot.send_message(
                event.from_user.id, text, reply_markup=keyboard
            )
            return

        if getattr(message, "photo", None):
            await _delete(message)
            await event.bot.send_message(
                message.chat.id, text, reply_markup=keyboard
            )
            return

        try:
            await message.edit_text(text, reply_markup=keyboard)
        except TelegramBadRequest as exc:
            reason = str(exc).lower()
            if "message is not modified" in reason:
                return
            logger.debug("edit_text failed (%s), sending a new message", exc)
            await message.answer(text, reply_markup=keyboard)
        return

    await event.answer(text, reply_markup=keyboard)


async def _delete(message: Message) -> None:
    try:
        await message.delete()
    except TelegramBadRequest:
        pass

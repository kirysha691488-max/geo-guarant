from __future__ import annotations

from aiogram import Router
from aiogram.filters import StateFilter
from aiogram.types import CallbackQuery, Message

from app.bot import keyboards, ui, views
from app.bot.i18n import Translator

router = Router(name="fallback")


@router.message(StateFilter(None))
async def fallback_message(message: Message, t: Translator) -> None:
    await ui.show(
        message, t("fallback.text"), keyboards.main_menu(t)
    )


@router.callback_query()
async def fallback_callback(callback: CallbackQuery, t: Translator) -> None:
    await ui.answer(callback, t("fallback.stale"))
    await ui.show(
        callback, views.main_menu_text(t), keyboards.main_menu(t)
    )

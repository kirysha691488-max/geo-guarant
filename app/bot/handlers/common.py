from __future__ import annotations

import logging

from aiogram import Bot, F, Router
from aiogram.filters import CommandObject, CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message
from sqlalchemy.ext.asyncio import AsyncSession

from app.bot import keyboards, ui, views
from app.bot.handlers.deals import handle_deal_entry
from app.bot.i18n import Translator
from app.config import get_settings
from app.db.models import Language, User
from app.db.repositories import apply_referral, referral_stats
from app.utils.giftlinks import referral_link
from app.utils.telegram import get_bot_username

logger = logging.getLogger(__name__)
router = Router(name="common")


@router.message(CommandStart(deep_link=True))
async def start_with_payload(
    message: Message,
    command: CommandObject,
    state: FSMContext,
    session: AsyncSession,
    user: User,
    t: Translator,
    bot: Bot,
) -> None:
    await state.clear()
    payload = (command.args or "").strip()

    logger.info(
        "Start from %s (@%s), payload=%r",
        message.from_user.id,
        message.from_user.username,
        payload,
    )

    if payload.startswith("ref_"):
        if await apply_referral(session, user, payload[4:]):
            await message.answer(t("ref.applied"))
    elif payload.startswith("deal_"):
        await handle_deal_entry(message, payload[5:], user, session, t, bot)
        return

    await ui.show(
        message, views.main_menu_text(t), keyboards.main_menu(t)
    )


@router.message(CommandStart())
async def start(
    message: Message, state: FSMContext, t: Translator
) -> None:
    await state.clear()
    logger.info(
        "Start from %s (@%s)", message.from_user.id, message.from_user.username
    )
    await ui.show(
        message, views.main_menu_text(t), keyboards.main_menu(t)
    )


@router.callback_query(F.data == "menu:main")
async def menu_main(
    callback: CallbackQuery, state: FSMContext, t: Translator
) -> None:
    await state.clear()
    await ui.answer(callback)
    await ui.show(
        callback, views.main_menu_text(t), keyboards.main_menu(t)
    )


@router.callback_query(F.data == "menu:language")
async def menu_language(callback: CallbackQuery, t: Translator) -> None:
    await ui.answer(callback)
    await ui.show(callback, t("lang.title"), keyboards.language_kb(t))


@router.callback_query(F.data.in_({"lang:ru", "lang:en"}))
async def set_language(
    callback: CallbackQuery, user: User, t: Translator
) -> None:
    language = Language.RU if callback.data == "lang:ru" else Language.EN
    user.language = language
    new_t = Translator(language)
    await ui.answer(callback, new_t(f"lang.changed_{language.value}"))
    await ui.show(callback, views.main_menu_text(new_t), keyboards.main_menu(new_t))


@router.callback_query(F.data == "menu:referral")
async def menu_referral(
    callback: CallbackQuery,
    session: AsyncSession,
    user: User,
    t: Translator,
    bot: Bot,
) -> None:
    settings = get_settings()
    invited, earned = await referral_stats(session, user.id)
    username = await get_bot_username(bot)
    earned_text = f"{earned.normalize():f}" if earned else "0"
    await ui.answer(callback)
    await ui.show(
        callback,
        t(
            "ref.title",
            percent=f"{settings.referral_percent:g}",
            count=invited,
            earned=earned_text,
            link=referral_link(username, user.referral_code),
        ),
        keyboards.back_menu_kb(t),
    )

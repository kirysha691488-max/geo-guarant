from __future__ import annotations

from aiogram import Bot, F, Router
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message
from sqlalchemy.ext.asyncio import AsyncSession

from app.bot import keyboards, ui, views
from app.bot.fields import ERROR_KEYS, FIELD_KEYS, NORMALIZERS, build_details
from app.bot.i18n import Translator
from app.bot.states import AdminStates
from app.config import get_settings
from app.db.models import DealStatus, PaymentMethod, User
from app.db.repositories import (
    count_active_deals,
    count_deals,
    count_users,
    get_deal_by_code,
    get_guarantor_requisite,
    get_requisite,
    set_deal_status,
    upsert_guarantor_requisite,
)
from app.services.notifications import notify_status
from app.utils.formatting import format_amount
from app.utils.telegram import get_bot_username

router = Router(name="admin")

ACTION_STATUS = {
    "gift": DealStatus.GIFT_HELD,
    "paid": DealStatus.PAID,
    "complete": DealStatus.COMPLETED,
    "cancel": DealStatus.CANCELLED,
}


def _is_admin(event: Message | CallbackQuery) -> bool:
    return bool(event.from_user and get_settings().is_admin(event.from_user.id))


async def _stats_text(session: AsyncSession, t: Translator) -> str:
    return t(
        "admin.title",
        users=await count_users(session),
        deals=await count_deals(session),
        active=await count_active_deals(session),
    )


async def _payout_text(
    session: AsyncSession, deal, t: Translator
) -> str | None:
    """Реквизиты продавца, чтобы админ знал, куда переводить деньги."""
    if deal.seller is None:
        return None
    method_title = t(f"method.{deal.method.value}")
    requisite = await get_requisite(session, deal.seller.id, deal.method)
    if requisite is None:
        return t("admin.payout_missing", method=method_title)
    return t(
        "admin.payout_title",
        code=deal.code,
        amount=format_amount(deal.amount, deal.currency),
        currency=deal.currency,
        method=method_title,
        details=views.format_details(deal.method, requisite.details, t),
    )


@router.message(Command("admin"))
async def admin_command(
    message: Message,
    state: FSMContext,
    session: AsyncSession,
    user: User,
    t: Translator,
) -> None:
    if not get_settings().is_admin(user.tg_id):
        return
    await state.clear()
    await message.answer(
        await _stats_text(session, t),
        reply_markup=keyboards.admin_menu_kb(t),
    )


@router.callback_query(F.data == "admin:stats")
async def admin_stats(
    callback: CallbackQuery,
    session: AsyncSession,
    user: User,
    t: Translator,
) -> None:
    if not get_settings().is_admin(user.tg_id):
        await ui.answer(callback, t("admin.no_access"), show_alert=True)
        return
    await ui.answer(callback)
    await ui.show(
        callback,
        await _stats_text(session, t),
        keyboards.admin_menu_kb(t),
    )


@router.callback_query(F.data == "admin:req")
async def admin_guarantor_menu(
    callback: CallbackQuery, user: User, t: Translator
) -> None:
    if not get_settings().is_admin(user.tg_id):
        await ui.answer(callback, t("admin.no_access"), show_alert=True)
        return
    await ui.answer(callback)
    await ui.show(
        callback,
        t("admin.guarantor_title"),
        keyboards.admin_guarantor_methods_kb(t),
    )


@router.callback_query(F.data.startswith("admin:reqm:"))
async def admin_guarantor_method(
    callback: CallbackQuery,
    state: FSMContext,
    session: AsyncSession,
    user: User,
    t: Translator,
) -> None:
    if not get_settings().is_admin(user.tg_id):
        await ui.answer(callback, t("admin.no_access"), show_alert=True)
        return

    try:
        method = PaymentMethod(callback.data.rsplit(":", 1)[-1])
    except ValueError:
        await ui.answer(callback)
        return

    await state.update_data(g_method=method.value, g_v1=None)
    await state.set_state(AdminStates.guarantor_v1)
    existing = await get_guarantor_requisite(session, method)

    await ui.answer(callback)
    if existing is not None:
        await ui.show(
            callback,
            t(
                "admin.guarantor_current",
                method=t(f"method.{method.value}"),
                details=views.format_details(method, existing.details, t),
            ),
            keyboards.back_menu_kb(t),
        )
        if callback.message is not None:
            await callback.message.answer(t(FIELD_KEYS[method][0]))
        return

    await ui.show(
        callback,
        t(FIELD_KEYS[method][0]),
        keyboards.back_menu_kb(t),
    )


@router.message(AdminStates.guarantor_v1)
async def admin_guarantor_v1(
    message: Message,
    state: FSMContext,
    session: AsyncSession,
    user: User,
    t: Translator,
) -> None:
    if not get_settings().is_admin(user.tg_id):
        return
    data = await state.get_data()
    method = PaymentMethod(data["g_method"])
    value = NORMALIZERS[method][0](message.text)
    if value is None:
        await message.answer(t(ERROR_KEYS[method][0]))
        return

    if len(FIELD_KEYS[method]) == 1:
        await _save_guarantor(message, state, session, user, t, method, [value])
        return

    await state.update_data(g_v1=value)
    await state.set_state(AdminStates.guarantor_v2)
    await message.answer(t(FIELD_KEYS[method][1]))


@router.message(AdminStates.guarantor_v2)
async def admin_guarantor_v2(
    message: Message,
    state: FSMContext,
    session: AsyncSession,
    user: User,
    t: Translator,
) -> None:
    if not get_settings().is_admin(user.tg_id):
        return
    data = await state.get_data()
    method = PaymentMethod(data["g_method"])
    value = NORMALIZERS[method][1](message.text)
    if value is None:
        await message.answer(t(ERROR_KEYS[method][1]))
        return

    values = [data.get("g_v1") or "", value]
    await _save_guarantor(message, state, session, user, t, method, values)


async def _save_guarantor(
    message: Message,
    state: FSMContext,
    session: AsyncSession,
    user: User,
    t: Translator,
    method: PaymentMethod,
    values: list[str],
) -> None:
    await upsert_guarantor_requisite(session, method, build_details(method, values))
    await state.clear()
    await message.answer(
        t("admin.guarantor_saved", method=t(f"method.{method.value}")),
        reply_markup=keyboards.admin_menu_kb(t),
    )


@router.callback_query(F.data == "admin:find")
async def admin_find(
    callback: CallbackQuery, state: FSMContext, user: User, t: Translator
) -> None:
    if not get_settings().is_admin(user.tg_id):
        await ui.answer(callback, t("admin.no_access"), show_alert=True)
        return
    await state.set_state(AdminStates.deal_lookup)
    await ui.answer(callback)
    await ui.show(callback, t("admin.deal_prompt"), keyboards.back_menu_kb(t))


@router.message(AdminStates.deal_lookup)
async def admin_lookup(
    message: Message,
    state: FSMContext,
    session: AsyncSession,
    user: User,
    t: Translator,
    bot: Bot,
) -> None:
    if not get_settings().is_admin(user.tg_id):
        return
    deal = await get_deal_by_code(session, message.text or "")
    if deal is None:
        await message.answer(t("admin.deal_not_found"))
        return

    await state.clear()
    username = await get_bot_username(bot)
    await message.answer(
        views.deal_card_text(deal, t, message.from_user.id, username),
        reply_markup=views.deal_card_kb(
            deal, t, user.id, username, is_admin=True
        ),
    )
    if deal.status is DealStatus.PAID:
        payout = await _payout_text(session, deal, t)
        if payout:
            await message.answer(payout)


@router.callback_query(F.data.startswith("admin:act:"))
async def admin_action(
    callback: CallbackQuery,
    session: AsyncSession,
    user: User,
    t: Translator,
    bot: Bot,
) -> None:
    if not get_settings().is_admin(user.tg_id):
        await ui.answer(callback, t("admin.no_access"), show_alert=True)
        return

    parts = callback.data.split(":", 3)
    if len(parts) != 4:
        await ui.answer(callback)
        return
    _, _, code, action = parts
    new_status = ACTION_STATUS.get(action)
    if new_status is None:
        await ui.answer(callback)
        return

    deal = await get_deal_by_code(session, code)
    if deal is None:
        await ui.answer(callback, t("admin.deal_not_found"), show_alert=True)
        return
    if deal.status.is_final and new_status is not DealStatus.CANCELLED:
        await ui.answer(callback, t("admin.action_done"))
        return

    await set_deal_status(
        session,
        deal,
        new_status,
        actor_id=user.id,
        kind=f"admin_{action}",
    )
    await session.flush()
    deal = await get_deal_by_code(session, code)
    await notify_status(bot, deal, new_status)

    if new_status is DealStatus.PAID:
        payout = await _payout_text(session, deal, t)
        if payout and callback.message is not None:
            await callback.message.answer(payout)

    username = await get_bot_username(bot)
    await ui.answer(callback, t("admin.action_done"))
    await ui.show(
        callback,
        views.deal_card_text(deal, t, user.id, username),
        views.deal_card_kb(deal, t, user.id, username, is_admin=True),
    )

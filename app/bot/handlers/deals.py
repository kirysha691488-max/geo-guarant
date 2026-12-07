from __future__ import annotations

import logging

from aiogram import Bot, F, Router
from aiogram.fsm.context import FSMContext
from aiogram.types import (
    CallbackQuery,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    Message,
)
from sqlalchemy.ext.asyncio import AsyncSession

from app.bot import keyboards, ui, views
from app.bot.i18n import Translator
from app.bot.states import DealWizard
from app.config import get_settings
from app.db.models import DealRole, DealStatus, PaymentMethod, User
from app.db.repositories import (
    create_deal,
    get_deal_by_code,
    get_guarantor_requisite,
    get_requisite,
    join_deal,
    mark_gift_received,
    set_deal_status,
)
from app.services.notifications import (
    notify_admins,
    notify_joined,
    notify_status,
    notify_user,
)
from app.utils.formatting import calculate_fee, format_amount
from app.utils.giftlinks import parse_gift_slug
from app.utils.telegram import get_bot_username
from app.utils.validators import parse_amount

logger = logging.getLogger(__name__)
router = Router(name="deals")


@router.callback_query(F.data == "menu:new_deal")
async def new_deal(
    callback: CallbackQuery, state: FSMContext, t: Translator
) -> None:
    await state.clear()
    await state.set_state(DealWizard.role)
    await ui.answer(callback)
    await ui.show(callback, t("deal.role_title"), keyboards.deal_role_kb(t))


@router.callback_query(DealWizard.role, F.data.startswith("deal:role:"))
async def choose_role(
    callback: CallbackQuery, state: FSMContext, t: Translator
) -> None:
    raw_role = callback.data.rsplit(":", 1)[-1]
    try:
        role = DealRole(raw_role)
    except ValueError:
        await ui.answer(callback)
        return

    await state.update_data(deal_role=role.value)
    await state.set_state(DealWizard.gift_link)
    await ui.answer(callback)
    await ui.show(
        callback,
        t(f"deal.gift_link_{role.value}"),
        keyboards.back_menu_kb(t),
    )


@router.message(DealWizard.gift_link)
async def gift_link_input(
    message: Message, state: FSMContext, t: Translator
) -> None:
    slug = parse_gift_slug(message.text)
    if slug is None:
        await message.answer(t("deal.invalid_link"))
        return

    await state.update_data(deal_slug=slug)
    await state.set_state(DealWizard.method)
    await message.answer(
        t("deal.method_title"), reply_markup=keyboards.methods_kb(t)
    )


@router.callback_query(DealWizard.method, F.data.startswith("deal:method:"))
async def choose_method(
    callback: CallbackQuery,
    state: FSMContext,
    session: AsyncSession,
    user: User,
    t: Translator,
) -> None:
    raw_method = callback.data.rsplit(":", 1)[-1]
    try:
        method = PaymentMethod(raw_method)
    except ValueError:
        await ui.answer(callback)
        return

    await state.update_data(deal_method=method.value)
    requisite = await get_requisite(session, user.id, method)
    if requisite is None:
        await ui.answer(callback)
        await ui.show(
            callback,
            t("deal.requisites_missing", method=t(f"method.{method.value}")),
            keyboards.requisites_missing_kb(t, method),
        )
        return

    await state.set_state(DealWizard.amount)
    await ui.answer(callback)
    await ui.show(
        callback,
        t("deal.amount_prompt", currency=method.currency),
        keyboards.back_menu_kb(t),
    )


@router.callback_query(F.data == "deal:back_to_methods")
async def back_to_methods(
    callback: CallbackQuery, state: FSMContext, t: Translator
) -> None:
    data = await state.get_data()
    if not data.get("deal_slug") or not data.get("deal_role"):
        await state.clear()
        await state.set_state(DealWizard.role)
        await ui.answer(callback)
        await ui.show(callback, t("deal.role_title"), keyboards.deal_role_kb(t))
        return

    await state.set_state(DealWizard.method)
    await ui.answer(callback)
    await ui.show(callback, t("deal.method_title"), keyboards.methods_kb(t))


@router.message(DealWizard.amount)
async def amount_input(
    message: Message, state: FSMContext, t: Translator
) -> None:
    data = await state.get_data()
    if not data.get("deal_method") or not data.get("deal_slug"):
        await state.clear()
        await message.answer(t("common.error"), reply_markup=keyboards.main_menu(t))
        return

    amount = parse_amount(message.text)
    if amount is None:
        await message.answer(t("deal.invalid_amount"))
        return

    method = PaymentMethod(data["deal_method"])
    role = DealRole(data["deal_role"])
    fee = calculate_fee(amount, get_settings().commission_percent)

    await state.update_data(deal_amount=str(amount))
    await state.set_state(DealWizard.confirm)
    await message.answer(
        t(
            "deal.summary",
            gift=data["deal_slug"],
            role=t(f"role.{role.value}"),
            method=t(f"method.{method.value}"),
            amount=format_amount(amount, method.currency),
            currency=method.currency,
            fee=format_amount(fee, method.currency),
        ),
        reply_markup=keyboards.confirm_deal_kb(t),
    )


@router.callback_query(DealWizard.confirm, F.data == "deal:edit_amount")
async def edit_amount(
    callback: CallbackQuery, state: FSMContext, t: Translator
) -> None:
    data = await state.get_data()
    method = PaymentMethod(data.get("deal_method", PaymentMethod.TON.value))
    await state.set_state(DealWizard.amount)
    await ui.answer(callback)
    await ui.show(
        callback,
        t("deal.amount_prompt", currency=method.currency),
        keyboards.back_menu_kb(t),
    )


@router.callback_query(DealWizard.confirm, F.data == "deal:confirm")
async def confirm_deal(
    callback: CallbackQuery,
    state: FSMContext,
    session: AsyncSession,
    user: User,
    t: Translator,
    bot: Bot,
) -> None:
    data = await state.get_data()
    if not all(
        data.get(key) for key in ("deal_role", "deal_slug", "deal_method", "deal_amount")
    ):
        await state.clear()
        await ui.answer(callback)
        await ui.show(
            callback, t("common.error"), keyboards.back_menu_kb(t)
        )
        return

    settings = get_settings()
    method = PaymentMethod(data["deal_method"])
    amount = parse_amount(data["deal_amount"])
    if amount is None:
        await state.clear()
        await ui.answer(callback)
        await ui.show(callback, t("common.error"), keyboards.back_menu_kb(t))
        return

    deal = await create_deal(
        session,
        creator=user,
        role=DealRole(data["deal_role"]),
        gift_slug=data["deal_slug"],
        method=method,
        amount=amount,
        fee=calculate_fee(amount, settings.commission_percent),
        lifetime_hours=settings.deal_lifetime_hours,
    )
    await state.clear()
    deal = await get_deal_by_code(session, deal.code)
    username = await get_bot_username(bot)
    invite_link = f"https://t.me/{username}?start=deal_{deal.code}"

    await ui.answer(callback)
    await ui.show(
        callback,
        t("deal.created", code=deal.code, link=invite_link),
        views.deal_created_kb(deal, t, username),
    )


@router.callback_query(F.data.startswith("deal:cancel:"))
async def cancel_deal(
    callback: CallbackQuery,
    session: AsyncSession,
    user: User,
    t: Translator,
    bot: Bot,
) -> None:
    settings = get_settings()
    code = callback.data.rsplit(":", 1)[-1]
    deal = await get_deal_by_code(session, code)
    if deal is None:
        await ui.answer(callback, t("deal.not_found"), show_alert=True)
        return

    if deal.participant_role(user.id) is None and not settings.is_admin(user.tg_id):
        await ui.answer(callback, t("deal.not_participant"), show_alert=True)
        return

    if deal.status not in (DealStatus.WAITING_COUNTERPARTY, DealStatus.WAITING_GIFT):
        await ui.answer(callback, t("common.error"), show_alert=True)
        return

    await set_deal_status(
        session, deal, DealStatus.CANCELLED, actor_id=user.id, kind="deal_cancelled"
    )
    await session.flush()
    deal = await get_deal_by_code(session, code)
    await notify_status(bot, deal, DealStatus.CANCELLED)

    username = await get_bot_username(bot)
    await ui.answer(callback, t("deal.cancelled", code=deal.code))
    await ui.show(
        callback,
        views.deal_card_text(deal, t, user.id, username),
        views.deal_card_kb(
            deal,
            t,
            user.id,
            username,
            is_admin=get_settings().is_admin(user.tg_id),
        ),
    )


@router.callback_query(F.data.startswith("deal:open:"))
async def open_deal(
    callback: CallbackQuery,
    session: AsyncSession,
    user: User,
    t: Translator,
    bot: Bot,
) -> None:
    code = callback.data.rsplit(":", 1)[-1]
    deal = await get_deal_by_code(session, code)
    if deal is None:
        await ui.answer(callback, t("deal.not_found"), show_alert=True)
        return

    if deal.participant_role(user.id) is None and not get_settings().is_admin(user.tg_id):
        await ui.answer(callback, t("deal.not_participant"), show_alert=True)
        return

    username = await get_bot_username(bot)
    await ui.answer(callback)
    await ui.show(
        callback,
        views.deal_card_text(deal, t, user.id, username),
        views.deal_card_kb(
            deal,
            t,
            user.id,
            username,
            is_admin=get_settings().is_admin(user.tg_id),
        ),
    )


@router.callback_query(F.data.startswith("deal:gift:"))
async def gift_to_guarantor(
    callback: CallbackQuery,
    session: AsyncSession,
    user: User,
    t: Translator,
) -> None:
    code = callback.data.rsplit(":", 1)[-1]
    deal = await get_deal_by_code(session, code)
    if deal is None:
        await ui.answer(callback, t("deal.not_found"), show_alert=True)
        return

    if deal.participant_role(user.id) is not DealRole.SELLER:
        await ui.answer(callback, t("deal.not_participant"), show_alert=True)
        return

    if deal.gift_received_at is not None:
        await ui.answer(callback, t("deal.gift_already_received"), show_alert=True)
        return

    if deal.status is DealStatus.WAITING_COUNTERPARTY:
        await ui.answer(callback, t("deal.gift_wait_counterparty"), show_alert=True)
        return

    if deal.status.is_final:
        await ui.answer(callback, t("common.error"), show_alert=True)
        return

    guarantor = get_settings().gift_account_username.lstrip("@")
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text=t("btn.open_guarantor_chat", guarantor=guarantor),
                    url=f"https://t.me/{guarantor}",
                )
            ],
            [
                InlineKeyboardButton(
                    text=t("btn.gift_sent"),
                    callback_data=f"deal:giftsent:{deal.code}",
                )
            ],
            [
                InlineKeyboardButton(
                    text=t("deal.back_to_deal"),
                    callback_data=f"deal:open:{deal.code}",
                )
            ],
        ]
    )
    await ui.answer(callback)
    if callback.message is not None:
        await callback.message.answer(
            t("deal.gift_send_title", code=deal.code, guarantor=guarantor),
            reply_markup=keyboard,
        )
    else:
        await callback.bot.send_message(
            callback.from_user.id,
            t("deal.gift_send_title", code=deal.code, guarantor=guarantor),
            reply_markup=keyboard,
        )


@router.callback_query(F.data.startswith("deal:giftsent:"))
async def gift_sent(
    callback: CallbackQuery,
    session: AsyncSession,
    user: User,
    t: Translator,
    bot: Bot,
) -> None:
    code = callback.data.rsplit(":", 1)[-1]
    deal = await get_deal_by_code(session, code)
    if deal is None:
        await ui.answer(callback, t("deal.not_found"), show_alert=True)
        return

    if deal.participant_role(user.id) is not DealRole.SELLER:
        await ui.answer(callback, t("deal.not_participant"), show_alert=True)
        return

    if deal.gift_received_at is not None:
        await ui.answer(callback, t("deal.gift_already_received"), show_alert=True)
        return

    if deal.status is DealStatus.WAITING_COUNTERPARTY:
        await ui.answer(callback, t("deal.gift_wait_counterparty"), show_alert=True)
        return

    if deal.status.is_final:
        await ui.answer(callback, t("common.error"), show_alert=True)
        return

    logger.info(
        "Gift marked sent: deal=%s seller=%s status=%s",
        deal.code,
        user.tg_id,
        deal.status.value,
    )

    if deal.status is DealStatus.WAITING_GIFT:
        await set_deal_status(
            session,
            deal,
            DealStatus.GIFT_HELD,
            actor_id=user.id,
            kind="gift_marked_sent",
        )
        await session.flush()
        deal = await get_deal_by_code(session, code)
        await notify_status(bot, deal, DealStatus.GIFT_HELD)
    else:
        # Покупатель уже оплатил (или оплата проверяется) — просто фиксируем
        # подарок, не откатывая статус сделки назад.
        await mark_gift_received(session, deal, actor_id=user.id)
        if deal.buyer is not None:
            buyer_t = Translator(deal.buyer.language)
            await notify_user(
                bot,
                deal.buyer,
                buyer_t("deal.notify_gift_marked", code=deal.code),
            )

    admin_t = Translator(get_settings().default_language)
    await notify_admins(
        bot,
        admin_t(
            "admin.notify_gift_sent",
            code=deal.code,
            guarantor=get_settings().gift_account_username.lstrip("@"),
        ),
    )
    await ui.answer(callback, t("deal.gift_sent_ok"), show_alert=True)


@router.callback_query(F.data.startswith("deal:payinfo:"))
async def payment_info(
    callback: CallbackQuery,
    session: AsyncSession,
    user: User,
    t: Translator,
) -> None:
    code = callback.data.rsplit(":", 1)[-1]
    deal = await get_deal_by_code(session, code)
    if deal is None:
        await ui.answer(callback, t("deal.not_found"), show_alert=True)
        return

    role = deal.participant_role(user.id)
    if role is not DealRole.BUYER and not get_settings().is_admin(user.tg_id):
        await ui.answer(callback, t("deal.not_participant"), show_alert=True)
        return

    method_title = t(f"method.{deal.method.value}")
    requisite = await get_guarantor_requisite(session, deal.method)
    if requisite is None:
        text = t("deal.payment_info_missing", method=method_title)
    else:
        text = t(
            "deal.payment_info_title",
            code=deal.code,
            amount=format_amount(deal.amount, deal.currency),
            currency=deal.currency,
            method=method_title,
            details=views.format_details(deal.method, requisite.details, t),
            guarantor=get_settings().gift_account_username.lstrip("@"),
        )

    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text=t("deal.back_to_deal"),
                    callback_data=f"deal:open:{deal.code}",
                )
            ]
        ]
    )
    await ui.answer(callback)
    if callback.message is not None:
        await callback.message.answer(text, reply_markup=keyboard)
    else:
        await callback.bot.send_message(
            callback.from_user.id, text, reply_markup=keyboard
        )


@router.callback_query(F.data.startswith("deal:paid:"))
async def buyer_paid(
    callback: CallbackQuery,
    session: AsyncSession,
    user: User,
    t: Translator,
    bot: Bot,
) -> None:
    code = callback.data.rsplit(":", 1)[-1]
    deal = await get_deal_by_code(session, code)
    if deal is None:
        await ui.answer(callback, t("deal.not_found"), show_alert=True)
        return

    if deal.participant_role(user.id) is not DealRole.BUYER:
        await ui.answer(callback, t("deal.not_participant"), show_alert=True)
        return

    if deal.status is DealStatus.WAITING_PAYMENT:
        await ui.answer(callback, t("deal.payment_already_claimed"), show_alert=True)
        return

    if deal.status not in (
        DealStatus.WAITING_COUNTERPARTY,
        DealStatus.WAITING_GIFT,
        DealStatus.GIFT_HELD,
    ):
        await ui.answer(callback, t("common.error"), show_alert=True)
        return

    await set_deal_status(
        session,
        deal,
        DealStatus.WAITING_PAYMENT,
        actor_id=user.id,
        kind="buyer_paid",
    )
    await session.flush()
    deal = await get_deal_by_code(session, code)

    # Одно короткое уведомление продавцу: покупатель оплатил товар.
    if deal.seller is not None:
        seller_t = Translator(deal.seller.language)
        await notify_user(
            bot,
            deal.seller,
            seller_t("deal.notify_buyer_paid", code=deal.code),
        )

    admin_t = Translator(get_settings().default_language)
    await notify_admins(
        bot,
        admin_t(
            "admin.notify_payment_claimed",
            code=deal.code,
            amount=format_amount(deal.amount, deal.currency),
            currency=deal.currency,
        ),
        exclude_tg_id=deal.seller.tg_id if deal.seller else None,
    )

    username = await get_bot_username(bot)
    await ui.answer(callback, t("deal.payment_claimed"), show_alert=True)
    await ui.show(
        callback,
        views.deal_card_text(deal, t, user.id, username),
        views.deal_card_kb(
            deal,
            t,
            user.id,
            username,
            is_admin=get_settings().is_admin(user.tg_id),
        ),
    )


async def handle_deal_entry(
    event: Message | CallbackQuery,
    code: str,
    user: User,
    session: AsyncSession,
    t: Translator,
    bot: Bot,
) -> None:
    deal = await get_deal_by_code(session, code)
    if deal is None:
        await ui.show(event, t("deal.not_found"), keyboards.back_menu_kb(t))
        return

    if deal.participant_role(user.id) is None:
        if deal.status.is_final:
            await ui.show(event, t("deal.not_found"), keyboards.back_menu_kb(t))
            return
        role = await join_deal(session, deal, user)
        if role is None:
            await ui.show(event, t("deal.already_full"), keyboards.back_menu_kb(t))
            return
        await session.flush()
        deal = await get_deal_by_code(session, code)
        await notify_joined(bot, deal, user)

    username = await get_bot_username(bot)
    await ui.show(
        event,
        views.deal_card_text(deal, t, user.id, username),
        views.deal_card_kb(
            deal,
            t,
            user.id,
            username,
            is_admin=get_settings().is_admin(user.tg_id),
        ),
    )

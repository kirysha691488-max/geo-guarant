from __future__ import annotations

from aiogram import F, Router
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message
from sqlalchemy.ext.asyncio import AsyncSession

from app.bot import keyboards, ui
from app.bot.i18n import Translator
from app.bot.states import WalletStates
from app.db.models import PaymentMethod, User
from app.db.repositories import upsert_requisite, upsert_wallet, get_wallet
from app.utils.validators import normalize_ton_address

router = Router(name="wallets")


@router.callback_query(F.data == "menu:wallet")
async def wallet_menu(
    callback: CallbackQuery,
    state: FSMContext,
    session: AsyncSession,
    user: User,
    t: Translator,
) -> None:
    await state.clear()
    await state.set_state(WalletStates.address)
    wallet = await get_wallet(session, user.id)
    text = t("wallet.title", address=wallet.address) if wallet else t("wallet.title_empty")
    await ui.answer(callback)
    await ui.show(callback, text, keyboards.wallet_kb(t))


@router.message(WalletStates.address)
async def wallet_save(
    message: Message,
    state: FSMContext,
    session: AsyncSession,
    user: User,
    t: Translator,
) -> None:
    address = normalize_ton_address(message.text)
    if address is None:
        await message.answer(t("wallet.invalid"))
        return

    await upsert_wallet(session, user.id, address)
    await upsert_requisite(
        session, user.id, PaymentMethod.TON, {"address": address}
    )
    await state.clear()
    await message.answer(
        t("wallet.saved", address=address),
        reply_markup=keyboards.back_menu_kb(t),
    )

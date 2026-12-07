from __future__ import annotations

from aiogram import F, Router
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message
from sqlalchemy.ext.asyncio import AsyncSession

from app.bot import keyboards, ui
from app.bot.fields import (
    ERROR_KEYS,
    FIELD_KEYS,
    NORMALIZERS,
    build_details,
)
from app.bot.i18n import Translator
from app.bot.states import DealWizard, RequisiteStates
from app.db.models import PaymentMethod, User
from app.db.repositories import upsert_requisite

router = Router(name="requisites")


def _method_from(data: str) -> PaymentMethod | None:
    try:
        return PaymentMethod(data.rsplit(":", 1)[-1])
    except ValueError:
        return None


async def _begin(
    callback: CallbackQuery,
    state: FSMContext,
    t: Translator,
    method: PaymentMethod,
    from_deal: bool,
) -> None:
    await state.update_data(
        req_method=method.value, req_v1=None, req_return=from_deal
    )
    await state.set_state(RequisiteStates.v1)
    await ui.answer(callback)
    await ui.show(callback, t(FIELD_KEYS[method][0]), keyboards.back_menu_kb(t))


@router.callback_query(F.data == "req:menu")
async def requisites_menu(
    callback: CallbackQuery, state: FSMContext, t: Translator
) -> None:
    await state.clear()
    await ui.answer(callback)
    await ui.show(callback, t("req.title"), keyboards.requisites_menu_kb(t))


@router.callback_query(F.data.startswith("req:method:"))
async def requisites_method(
    callback: CallbackQuery, state: FSMContext, t: Translator
) -> None:
    method = _method_from(callback.data)
    if method is None:
        await ui.answer(callback)
        return
    await _begin(callback, state, t, method, from_deal=False)


@router.callback_query(F.data.startswith("req:from_deal:"))
async def requisites_from_deal(
    callback: CallbackQuery, state: FSMContext, t: Translator
) -> None:
    method = _method_from(callback.data)
    if method is None:
        await ui.answer(callback)
        return
    await _begin(callback, state, t, method, from_deal=True)


@router.message(RequisiteStates.v1)
async def requisite_first_value(
    message: Message,
    state: FSMContext,
    session: AsyncSession,
    user: User,
    t: Translator,
) -> None:
    data = await state.get_data()
    method = PaymentMethod(data["req_method"])
    normalizer = NORMALIZERS[method][0]
    value = normalizer(message.text)
    if value is None:
        await message.answer(t(ERROR_KEYS[method][0]))
        return

    if len(FIELD_KEYS[method]) == 1:
        await _finish(message, state, session, user, t, method, [value])
        return

    await state.update_data(req_v1=value)
    await state.set_state(RequisiteStates.v2)
    await message.answer(t(FIELD_KEYS[method][1]))


@router.message(RequisiteStates.v2)
async def requisite_second_value(
    message: Message,
    state: FSMContext,
    session: AsyncSession,
    user: User,
    t: Translator,
) -> None:
    data = await state.get_data()
    method = PaymentMethod(data["req_method"])
    value = NORMALIZERS[method][1](message.text)
    if value is None:
        await message.answer(t(ERROR_KEYS[method][1]))
        return

    values = [data.get("req_v1") or "", value]
    await _finish(message, state, session, user, t, method, values)


async def _finish(
    message: Message,
    state: FSMContext,
    session: AsyncSession,
    user: User,
    t: Translator,
    method: PaymentMethod,
    values: list[str],
) -> None:
    details = build_details(method, values)
    await upsert_requisite(session, user.id, method, details)

    data = await state.get_data()
    method_title = t(f"method.{method.value}")
    saved_text = t("req.saved", method=method_title)

    if data.get("req_return"):
        await state.update_data(req_return=False)
        await state.set_state(DealWizard.method)
        await message.answer(saved_text)
        await message.answer(
            t("deal.method_title"), reply_markup=keyboards.methods_kb(t)
        )
        return

    await state.clear()
    await message.answer(saved_text, reply_markup=keyboards.back_menu_kb(t))

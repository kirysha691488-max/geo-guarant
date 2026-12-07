from __future__ import annotations

from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup

from app.bot.i18n import Translator
from app.db.models import PaymentMethod

METHODS: tuple[PaymentMethod, ...] = (
    PaymentMethod.TON,
    PaymentMethod.SBP_RF,
    PaymentMethod.CARD_RF,
    PaymentMethod.CARD_UA,
    PaymentMethod.STARS,
)


def _button(text: str, data: str) -> InlineKeyboardButton:
    return InlineKeyboardButton(text=text, callback_data=data)


def main_menu(t: Translator) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [_button(t("btn.wallet"), "menu:wallet")],
            [_button(t("btn.new_deal"), "menu:new_deal")],
            [_button(t("btn.referral"), "menu:referral")],
            [_button(t("btn.language"), "menu:language")],
        ]
    )


def back_menu_kb(t: Translator) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[[_button(t("btn.back_menu"), "menu:main")]]
    )


def language_kb(t: Translator) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [_button(t("btn.lang_ru"), "lang:ru")],
            [_button(t("btn.lang_en"), "lang:en")],
            [_button(t("btn.back_menu"), "menu:main")],
        ]
    )


def wallet_kb(t: Translator) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [_button(t("btn.requisites"), "req:menu")],
            [_button(t("btn.back_menu"), "menu:main")],
        ]
    )


def deal_role_kb(t: Translator) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [_button(t("btn.buyer"), "deal:role:buyer")],
            [_button(t("btn.seller"), "deal:role:seller")],
            [_button(t("btn.back_menu"), "menu:main")],
        ]
    )


def method_rows(t: Translator, prefix: str) -> list[list[InlineKeyboardButton]]:
    rows: list[list[InlineKeyboardButton]] = []
    pair: list[InlineKeyboardButton] = []
    for method in METHODS:
        pair.append(_button(t(f"method.{method.value}"), f"{prefix}{method.value}"))
        if len(pair) == 2:
            rows.append(pair)
            pair = []
    if pair:
        rows.append(pair)
    return rows


def methods_kb(t: Translator) -> InlineKeyboardMarkup:
    rows = method_rows(t, "deal:method:")
    rows.append([_button(t("btn.back_menu"), "menu:main")])
    return InlineKeyboardMarkup(inline_keyboard=rows)


def requisites_missing_kb(t: Translator, method: PaymentMethod) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [_button(t("btn.bind_requisites"), f"req:from_deal:{method.value}")],
            [_button(t("btn.back_to_deal"), "deal:back_to_methods")],
            [_button(t("btn.back_menu"), "menu:main")],
        ]
    )


def requisites_menu_kb(t: Translator) -> InlineKeyboardMarkup:
    rows = method_rows(t, "req:method:")
    rows.append([_button(t("btn.back_menu"), "menu:main")])
    return InlineKeyboardMarkup(inline_keyboard=rows)


def confirm_deal_kb(t: Translator) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [_button(t("btn.create_deal"), "deal:confirm")],
            [_button(t("btn.edit_amount"), "deal:edit_amount")],
            [_button(t("btn.back_menu"), "menu:main")],
        ]
    )


def admin_menu_kb(t: Translator) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [_button(t("btn.admin_stats"), "admin:stats")],
            [_button(t("btn.admin_guarantor"), "admin:req")],
            [_button(t("btn.admin_find"), "admin:find")],
            [_button(t("btn.main_menu"), "menu:main")],
        ]
    )


def admin_guarantor_methods_kb(t: Translator) -> InlineKeyboardMarkup:
    rows = method_rows(t, "admin:reqm:")
    rows.append([_button(t("btn.back_menu"), "menu:main")])
    return InlineKeyboardMarkup(inline_keyboard=rows)

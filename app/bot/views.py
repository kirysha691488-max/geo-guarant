from __future__ import annotations

from urllib.parse import quote

from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup

from app.bot.i18n import Translator
from app.config import get_settings
from app.db.models import Deal, DealRole, DealStatus, PaymentMethod, User
from app.utils.formatting import format_amount
from app.utils.giftlinks import deal_invite_link


def main_menu_text(t: Translator) -> str:
    return t("menu.text", brand=get_settings().brand_name)


def user_label(user: User | None, t: Translator) -> str:
    if user is None:
        return t("deal.card_no_participant")
    if user.username:
        return f"@{user.username}"
    return f"ID {user.tg_id}"


def format_details(method: PaymentMethod, details: dict, t: Translator) -> str:
    if method is PaymentMethod.SBP_RF:
        return t(
            "req.details.sbp",
            phone=details.get("phone", "—"),
            bank=details.get("bank", "—"),
        )
    if method in (PaymentMethod.CARD_RF, PaymentMethod.CARD_UA):
        return t(
            "req.details.card",
            number=details.get("number", "—"),
            holder=details.get("holder", "—"),
        )
    if method is PaymentMethod.STARS:
        return t("req.details.stars", username=details.get("username", "—"))
    return t("req.details.ton", address=details.get("address", "—"))


def deal_card_text(
    deal: Deal, t: Translator, viewer_id: int, bot_username: str
) -> str:
    lines = [t("deal.card_title", code=deal.code)]
    lines.append(t("deal.card_gift", url=deal.gift_url, slug=deal.gift_slug))

    role = deal.participant_role(viewer_id)
    lines.append(t("deal.card_method", method=t(f"method.{deal.method.value}")))
    lines.append(
        t(
            "deal.card_amount",
            amount=format_amount(deal.amount, deal.currency),
            currency=deal.currency,
        )
    )
    if deal.fee and deal.fee > 0:
        lines.append(
            t(
                "deal.card_fee",
                fee=format_amount(deal.fee, deal.currency),
                currency=deal.currency,
            )
        )
    guarantor = get_settings().gift_account_username.lstrip("@")
    lines.append(t("deal.card_guarantor", guarantor=guarantor))
    if role is DealRole.BUYER and deal.status in (
        DealStatus.WAITING_COUNTERPARTY,
        DealStatus.WAITING_GIFT,
        DealStatus.GIFT_HELD,
    ):
        lines.append("")
        lines.append(
            t(
                "deal.payment_hint",
                amount=format_amount(deal.amount, deal.currency),
                currency=deal.currency,
            )
        )
    elif role is DealRole.BUYER and deal.status is DealStatus.WAITING_PAYMENT:
        lines.append("")
        lines.append(t("deal.payment_check_hint"))
    lines.append(t("deal.card_buyer", buyer=user_label(deal.buyer, t)))
    lines.append(t("deal.card_seller", seller=user_label(deal.seller, t)))

    text = "\n".join(lines)
    if deal.status is DealStatus.WAITING_COUNTERPARTY:
        text += t(
            "deal.invite_line",
            link=deal_invite_link(bot_username, deal.code),
        )
    return text


def deal_created_kb(
    deal: Deal, t: Translator, bot_username: str
) -> InlineKeyboardMarkup:
    link = deal_invite_link(bot_username, deal.code)
    share_url = (
        "https://t.me/share/url?url="
        + quote(link, safe="")
        + "&text="
        + quote(f"Сделка #{deal.code} — присоединяйтесь", safe="")
    )
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text=t("btn.share_invite"), url=share_url)],
            [
                InlineKeyboardButton(
                    text=t("btn.open_deal"),
                    callback_data=f"deal:open:{deal.code}",
                )
            ],
            [
                InlineKeyboardButton(
                    text=t("btn.cancel_deal"),
                    callback_data=f"deal:cancel:{deal.code}",
                )
            ],
            [InlineKeyboardButton(text=t("btn.main_menu"), callback_data="menu:main")],
        ]
    )


def deal_card_kb(
    deal: Deal,
    t: Translator,
    viewer_id: int,
    bot_username: str,
    is_admin: bool = False,
) -> InlineKeyboardMarkup:
    rows: list[list[InlineKeyboardButton]] = []

    participant_role = deal.participant_role(viewer_id)
    if (
        participant_role is DealRole.SELLER
        and deal.gift_received_at is None
        and not deal.status.is_final
    ):
        rows.append(
            [
                InlineKeyboardButton(
                    text=t("btn.send_gift"),
                    callback_data=f"deal:gift:{deal.code}",
                )
            ]
        )
    if participant_role is DealRole.BUYER and deal.status in (
        DealStatus.WAITING_COUNTERPARTY,
        DealStatus.WAITING_GIFT,
        DealStatus.GIFT_HELD,
        DealStatus.WAITING_PAYMENT,
    ):
        rows.append(
            [
                InlineKeyboardButton(
                    text=t("btn.send_money"),
                    callback_data=f"deal:payinfo:{deal.code}",
                )
            ]
        )
    if participant_role is DealRole.BUYER and deal.status in (
        DealStatus.WAITING_COUNTERPARTY,
        DealStatus.WAITING_GIFT,
        DealStatus.GIFT_HELD,
    ):
        rows.append(
            [
                InlineKeyboardButton(
                    text=t("btn.i_paid"),
                    callback_data=f"deal:paid:{deal.code}",
                )
            ]
        )

    is_participant = participant_role is not None
    cancel_added = False
    if is_participant and deal.status in (
        DealStatus.WAITING_COUNTERPARTY,
        DealStatus.WAITING_GIFT,
    ):
        rows.append(
            [
                InlineKeyboardButton(
                    text=t("btn.cancel_deal"), callback_data=f"deal:cancel:{deal.code}"
                )
            ]
        )
        cancel_added = True

    if is_admin and not deal.status.is_final:
        actions: list[InlineKeyboardButton] = []
        if deal.status in (DealStatus.GIFT_HELD, DealStatus.WAITING_PAYMENT):
            actions.append(
                InlineKeyboardButton(
                    text=t("btn.admin_paid"),
                    callback_data=f"admin:act:{deal.code}:paid",
                )
            )
        if deal.status is DealStatus.PAID:
            actions.append(
                InlineKeyboardButton(
                    text=t("btn.admin_complete"),
                    callback_data=f"admin:act:{deal.code}:complete",
                )
            )
        if actions:
            rows.append(actions)
        if not cancel_added:
            rows.append(
                [
                    InlineKeyboardButton(
                        text=t("btn.admin_cancel"),
                        callback_data=f"admin:act:{deal.code}:cancel",
                    )
                ]
            )

    rows.append([InlineKeyboardButton(text=t("btn.main_menu"), callback_data="menu:main")])
    return InlineKeyboardMarkup(inline_keyboard=rows)

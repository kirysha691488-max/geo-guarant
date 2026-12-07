from datetime import datetime, timezone
from decimal import Decimal

from app.bot import views
from app.bot.i18n import Translator
from app.db.models import Deal, DealRole, DealStatus, PaymentMethod

SELLER_ID = 1
BUYER_ID = 2


def make_deal(
    status: DealStatus,
    *,
    gift_received_at: datetime | None = None,
) -> Deal:
    return Deal(
        code="ABC123",
        creator_id=SELLER_ID,
        creator_role=DealRole.SELLER,
        buyer_id=BUYER_ID,
        seller_id=SELLER_ID,
        gift_url="https://t.me/nft/PlushPepe-1",
        gift_slug="PlushPepe-1",
        method=PaymentMethod.TON,
        amount=Decimal("10"),
        fee=Decimal("0"),
        currency="TON",
        status=status,
        gift_received_at=gift_received_at,
    )


def gift_button_present(deal: Deal, viewer_id: int = SELLER_ID) -> bool:
    keyboard = views.deal_card_kb(deal, Translator("ru"), viewer_id, "testbot")
    return any(
        button.callback_data == f"deal:gift:{deal.code}"
        for row in keyboard.inline_keyboard
        for button in row
    )


def test_gift_button_hidden_before_counterparty_joins() -> None:
    deal = make_deal(DealStatus.WAITING_COUNTERPARTY)
    assert deal.can_send_gift is False
    assert gift_button_present(deal) is False


def test_gift_button_available_at_waiting_gift() -> None:
    deal = make_deal(DealStatus.WAITING_GIFT)
    assert deal.can_send_gift is True
    assert gift_button_present(deal) is True


def test_gift_button_stays_available_after_buyer_paid() -> None:
    # Регрессия: после отметки оплаты кнопка пропадала/не работала.
    for status in (DealStatus.WAITING_PAYMENT, DealStatus.PAID):
        deal = make_deal(status)
        assert deal.can_send_gift is True
        assert gift_button_present(deal) is True


def test_gift_button_hidden_once_gift_received() -> None:
    deal = make_deal(
        DealStatus.WAITING_PAYMENT,
        gift_received_at=datetime.now(timezone.utc),
    )
    assert deal.can_send_gift is False
    assert gift_button_present(deal) is False


def test_gift_button_hidden_for_final_deals() -> None:
    for status in (DealStatus.COMPLETED, DealStatus.CANCELLED):
        deal = make_deal(status)
        assert deal.can_send_gift is False
        assert gift_button_present(deal) is False


def test_gift_button_hidden_for_buyer() -> None:
    deal = make_deal(DealStatus.WAITING_GIFT)
    assert gift_button_present(deal, viewer_id=BUYER_ID) is False

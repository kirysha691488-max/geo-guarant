from decimal import Decimal

from app.utils.formatting import calculate_fee, format_amount
from app.utils.giftlinks import deal_invite_link, parse_gift_slug, referral_link
from app.utils.validators import (
    normalize_card,
    normalize_phone,
    normalize_ton_address,
    normalize_username,
    parse_amount,
)


def test_parse_gift_slug() -> None:
    assert parse_gift_slug("https://t.me/nft/PlushPepe-1") == "PlushPepe-1"
    assert parse_gift_slug("t.me/nft/PlushPepe") == "PlushPepe"
    assert parse_gift_slug("https://example.com/nft/PlushPepe") is None
    assert parse_gift_slug("hello") is None


def test_links() -> None:
    assert deal_invite_link("mybot", "ABC123") == "https://t.me/mybot?start=deal_ABC123"
    assert referral_link("mybot", "refcode") == "https://t.me/mybot?start=ref_refcode"


def test_ton_address() -> None:
    valid = "EQ" + "A" * 46
    assert normalize_ton_address(valid) == valid
    assert normalize_ton_address("invalid") is None


def test_phone_and_card() -> None:
    assert normalize_phone("8 (900) 000-00-00") == "+79000000000"
    assert normalize_phone("+7 900 000 00 00") == "+79000000000"
    assert normalize_phone("123") is None
    assert normalize_card("1234 5678 9012 3456") == "1234567890123456"
    assert normalize_card("123") is None
    assert normalize_username("@username") == "username"


def test_amounts() -> None:
    assert parse_amount("1 500,50") == Decimal("1500.50")
    assert parse_amount("-10") is None
    assert parse_amount("abc") is None
    assert format_amount(Decimal("1500.5"), "RUB") == "1 500,50"
    assert format_amount(Decimal("1.5000"), "TON") == "1.5"
    assert calculate_fee(Decimal("1000"), 2) == Decimal("20.0000")

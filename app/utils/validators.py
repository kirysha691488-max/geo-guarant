from __future__ import annotations

import re
from decimal import Decimal, InvalidOperation

TON_ADDRESS_RE = re.compile(r"^(?:EQ|UQ|kQ|0Q)[A-Za-z0-9_-]{46}$")
TON_RAW_RE = re.compile(r"^-?\d+:[0-9a-fA-F]{64}$")
USERNAME_RE = re.compile(r"^[A-Za-z0-9_]{4,32}$")


def normalize_ton_address(raw: str | None) -> str | None:
    if not raw:
        return None
    value = raw.strip()
    if TON_ADDRESS_RE.match(value) or TON_RAW_RE.match(value):
        return value
    return None


def normalize_phone(raw: str | None) -> str | None:
    if not raw:
        return None
    digits = re.sub(r"\D", "", raw)
    if len(digits) == 11 and digits.startswith("8"):
        digits = "7" + digits[1:]
    elif len(digits) == 10:
        digits = "7" + digits
    if 11 <= len(digits) <= 15:
        return "+" + digits
    return None


def normalize_card(raw: str | None) -> str | None:
    if not raw:
        return None
    digits = re.sub(r"\D", "", raw)
    if 16 <= len(digits) <= 19:
        return digits
    return None


def normalize_username(raw: str | None) -> str | None:
    if not raw:
        return None
    value = raw.strip()
    value = re.sub(r"^https?://t\.me/", "", value, flags=re.IGNORECASE)
    value = value.lstrip("@")
    if USERNAME_RE.match(value):
        return value
    return None


def parse_amount(raw: str | None) -> Decimal | None:
    if not raw:
        return None
    value = raw.strip().replace(" ", "").replace("\u00a0", "").replace(",", ".")
    try:
        amount = Decimal(value)
    except (InvalidOperation, ValueError):
        return None
    if amount <= 0 or amount > Decimal("1000000000000"):
        return None
    return amount

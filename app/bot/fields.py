from __future__ import annotations

from typing import Callable

from app.db.models import PaymentMethod
from app.utils.validators import (
    normalize_card,
    normalize_phone,
    normalize_ton_address,
    normalize_username,
)

Normalizer = Callable[[str | None], str | None]

FIELD_KEYS: dict[PaymentMethod, list[str]] = {
    PaymentMethod.TON: ["req.prompt.ton_address"],
    PaymentMethod.SBP_RF: ["req.prompt.sbp_phone", "req.prompt.sbp_bank"],
    PaymentMethod.CARD_RF: ["req.prompt.card_number", "req.prompt.card_holder"],
    PaymentMethod.CARD_UA: ["req.prompt.card_number", "req.prompt.card_holder"],
    PaymentMethod.STARS: ["req.prompt.stars_username"],
}

ERROR_KEYS: dict[PaymentMethod, list[str]] = {
    PaymentMethod.TON: ["req.invalid_address"],
    PaymentMethod.SBP_RF: ["req.invalid_phone", "req.invalid_bank"],
    PaymentMethod.CARD_RF: ["req.invalid_card", "req.invalid_holder"],
    PaymentMethod.CARD_UA: ["req.invalid_card", "req.invalid_holder"],
    PaymentMethod.STARS: ["req.invalid_username"],
}


def _text_field(raw: str | None) -> str | None:
    if not raw:
        return None
    value = raw.strip()
    return value if len(value) >= 2 else None


NORMALIZERS: dict[PaymentMethod, list[Normalizer]] = {
    PaymentMethod.TON: [normalize_ton_address],
    PaymentMethod.SBP_RF: [normalize_phone, _text_field],
    PaymentMethod.CARD_RF: [normalize_card, _text_field],
    PaymentMethod.CARD_UA: [normalize_card, _text_field],
    PaymentMethod.STARS: [normalize_username],
}


def build_details(method: PaymentMethod, values: list[str]) -> dict[str, str]:
    if method is PaymentMethod.TON:
        return {"address": values[0]}
    if method is PaymentMethod.SBP_RF:
        return {"phone": values[0], "bank": values[1]}
    if method in (PaymentMethod.CARD_RF, PaymentMethod.CARD_UA):
        return {"number": values[0], "holder": values[1]}
    return {"username": values[0]}

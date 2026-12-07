from __future__ import annotations

from decimal import ROUND_HALF_UP, Decimal

FIAT_CURRENCIES = {"RUB", "UAH"}


def format_amount(value: Decimal | int | float, currency: str) -> str:
    amount = Decimal(str(value))
    if currency in FIAT_CURRENCIES:
        quantized = amount.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
        text = f"{quantized:,.2f}".replace(",", " ").replace(".", ",")
        return text
    quantized = amount.quantize(Decimal("0.0001"), rounding=ROUND_HALF_UP)
    text = f"{quantized:f}"
    if "." in text:
        text = text.rstrip("0").rstrip(".")
    return text


def calculate_fee(amount: Decimal, percent: float) -> Decimal:
    fee = amount * Decimal(str(percent)) / Decimal("100")
    return fee.quantize(Decimal("0.0001"), rounding=ROUND_HALF_UP)

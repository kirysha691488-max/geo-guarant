from __future__ import annotations

import enum
from datetime import datetime, timezone
from decimal import Decimal
from typing import Any

from sqlalchemy import (
    JSON,
    BigInteger,
    Boolean,
    DateTime,
    Enum as SaEnum,
    ForeignKey,
    Numeric,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


def enum_type(enum_cls: type[enum.Enum], name: str) -> SaEnum:
    return SaEnum(
        enum_cls,
        name=name,
        values_callable=lambda e: [member.value for member in e],
        validate_strings=True,
    )


class Language(str, enum.Enum):
    RU = "ru"
    EN = "en"


class PaymentMethod(str, enum.Enum):
    TON = "ton"
    SBP_RF = "sbp_rf"
    CARD_RF = "card_rf"
    CARD_UA = "card_ua"
    STARS = "stars"

    @property
    def currency(self) -> str:
        return {
            PaymentMethod.TON: "TON",
            PaymentMethod.SBP_RF: "RUB",
            PaymentMethod.CARD_RF: "RUB",
            PaymentMethod.CARD_UA: "UAH",
            PaymentMethod.STARS: "STARS",
        }[self]


class DealRole(str, enum.Enum):
    BUYER = "buyer"
    SELLER = "seller"

    @property
    def opposite(self) -> "DealRole":
        return DealRole.SELLER if self is DealRole.BUYER else DealRole.BUYER


class DealStatus(str, enum.Enum):
    WAITING_COUNTERPARTY = "waiting_counterparty"
    WAITING_GIFT = "waiting_gift"
    GIFT_HELD = "gift_held"
    WAITING_PAYMENT = "waiting_payment"
    PAID = "paid"
    COMPLETED = "completed"
    CANCELLED = "cancelled"
    DISPUTED = "disputed"

    @property
    def is_final(self) -> bool:
        return self in (DealStatus.COMPLETED, DealStatus.CANCELLED)

    @property
    def is_active(self) -> bool:
        return not self.is_final


class TimestampMixin:
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow, nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False
    )


class User(TimestampMixin, Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)
    tg_id: Mapped[int] = mapped_column(BigInteger, unique=True, index=True, nullable=False)
    username: Mapped[str | None] = mapped_column(String(64))
    first_name: Mapped[str] = mapped_column(String(255), default="")
    language: Mapped[Language] = mapped_column(
        enum_type(Language, "language"), default=Language.RU, nullable=False
    )
    referral_code: Mapped[str] = mapped_column(String(16), unique=True, index=True)
    referred_by_id: Mapped[int | None] = mapped_column(
        ForeignKey("users.id", ondelete="SET NULL")
    )
    is_banned: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    def __repr__(self) -> str:  # pragma: no cover
        return f"<User {self.tg_id} @{self.username}>"


class Wallet(TimestampMixin, Base):
    __tablename__ = "wallets"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False
    )
    address: Mapped[str] = mapped_column(String(128), nullable=False)
    network: Mapped[str] = mapped_column(String(16), default="TON", nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)


class Requisite(TimestampMixin, Base):
    __tablename__ = "requisites"
    __table_args__ = (
        UniqueConstraint("user_id", "method", name="uq_requisite_user_method"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False
    )
    method: Mapped[PaymentMethod] = mapped_column(
        enum_type(PaymentMethod, "payment_method"), nullable=False
    )
    details: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict, nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)


class GuarantorRequisite(TimestampMixin, Base):
    __tablename__ = "guarantor_requisites"

    id: Mapped[int] = mapped_column(primary_key=True)
    method: Mapped[PaymentMethod] = mapped_column(
        enum_type(PaymentMethod, "payment_method"), unique=True, nullable=False
    )
    details: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict, nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)


class Deal(TimestampMixin, Base):
    __tablename__ = "deals"

    id: Mapped[int] = mapped_column(primary_key=True)
    code: Mapped[str] = mapped_column(String(12), unique=True, index=True, nullable=False)

    creator_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="RESTRICT"), index=True, nullable=False
    )
    creator_role: Mapped[DealRole] = mapped_column(
        enum_type(DealRole, "deal_role"), nullable=False
    )
    buyer_id: Mapped[int | None] = mapped_column(
        ForeignKey("users.id", ondelete="SET NULL"), index=True
    )
    seller_id: Mapped[int | None] = mapped_column(
        ForeignKey("users.id", ondelete="SET NULL"), index=True
    )

    gift_url: Mapped[str] = mapped_column(String(512), nullable=False)
    gift_slug: Mapped[str] = mapped_column(String(128), nullable=False)

    method: Mapped[PaymentMethod] = mapped_column(
        enum_type(PaymentMethod, "payment_method"), nullable=False
    )
    amount: Mapped[Decimal] = mapped_column(Numeric(18, 4), nullable=False)
    fee: Mapped[Decimal] = mapped_column(Numeric(18, 4), default=Decimal("0"), nullable=False)
    currency: Mapped[str] = mapped_column(String(8), nullable=False)

    status: Mapped[DealStatus] = mapped_column(
        enum_type(DealStatus, "deal_status"),
        default=DealStatus.WAITING_COUNTERPARTY,
        nullable=False,
        index=True,
    )

    buyer_requisite_id: Mapped[int | None] = mapped_column(
        ForeignKey("requisites.id", ondelete="SET NULL")
    )
    seller_requisite_id: Mapped[int | None] = mapped_column(
        ForeignKey("requisites.id", ondelete="SET NULL")
    )
    guarantor_details: Mapped[dict[str, Any] | None] = mapped_column(JSON)

    gift_received_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    paid_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    completed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    expires_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    cancel_reason: Mapped[str | None] = mapped_column(Text)
    admin_note: Mapped[str | None] = mapped_column(Text)

    buyer: Mapped[User | None] = relationship(foreign_keys=[buyer_id], lazy="selectin")
    seller: Mapped[User | None] = relationship(foreign_keys=[seller_id], lazy="selectin")

    def participant_role(self, user_id: int) -> DealRole | None:
        if self.buyer_id == user_id:
            return DealRole.BUYER
        if self.seller_id == user_id:
            return DealRole.SELLER
        return None

    @property
    def can_send_gift(self) -> bool:
        """Продавец может передать подарок, пока гарант его не получил."""
        return (
            self.gift_received_at is None
            and not self.status.is_final
            and self.status is not DealStatus.WAITING_COUNTERPARTY
        )

    def __repr__(self) -> str:  # pragma: no cover
        return f"<Deal {self.code} {self.status.value}>"


class DealEvent(TimestampMixin, Base):
    __tablename__ = "deal_events"

    id: Mapped[int] = mapped_column(primary_key=True)
    deal_id: Mapped[int] = mapped_column(
        ForeignKey("deals.id", ondelete="CASCADE"), index=True, nullable=False
    )
    actor_id: Mapped[int | None] = mapped_column(
        ForeignKey("users.id", ondelete="SET NULL")
    )
    kind: Mapped[str] = mapped_column(String(48), nullable=False)
    payload: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict, nullable=False)


class GiftDeposit(TimestampMixin, Base):
    __tablename__ = "gift_deposits"

    id: Mapped[int] = mapped_column(primary_key=True)
    tg_message_id: Mapped[int | None] = mapped_column(BigInteger)
    sender_id: Mapped[int | None] = mapped_column(BigInteger, index=True)
    sender_username: Mapped[str | None] = mapped_column(String(64))
    gift_id: Mapped[int | None] = mapped_column(BigInteger)
    gift_slug: Mapped[str | None] = mapped_column(String(128), index=True)
    unique_id: Mapped[str | None] = mapped_column(String(64))
    status: Mapped[str] = mapped_column(String(32), default="received", nullable=False)
    raw: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict, nullable=False)
    deal_id: Mapped[int | None] = mapped_column(
        ForeignKey("deals.id", ondelete="SET NULL"), index=True
    )


class ReferralReward(TimestampMixin, Base):
    __tablename__ = "referral_rewards"

    id: Mapped[int] = mapped_column(primary_key=True)
    referrer_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False
    )
    referred_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False
    )
    deal_id: Mapped[int | None] = mapped_column(
        ForeignKey("deals.id", ondelete="SET NULL")
    )
    amount: Mapped[Decimal] = mapped_column(Numeric(18, 4), default=Decimal("0"))
    currency: Mapped[str] = mapped_column(String(8), default="TON")
    status: Mapped[str] = mapped_column(String(16), default="pending", nullable=False)

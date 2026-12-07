from __future__ import annotations

import secrets
from datetime import datetime, timedelta, timezone
from decimal import Decimal
from typing import Any

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.db.models import (
    Deal,
    DealEvent,
    DealRole,
    DealStatus,
    GiftDeposit,
    GuarantorRequisite,
    Language,
    PaymentMethod,
    ReferralReward,
    Requisite,
    User,
    Wallet,
)
from app.utils.giftlinks import gift_url

DEAL_ALPHABET = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"
REF_ALPHABET = "abcdefghijkmnopqrstuvwxyz23456789"


def _random_code(alphabet: str, length: int) -> str:
    return "".join(secrets.choice(alphabet) for _ in range(length))


def _guess_language(lang_code: str | None, default: str = "ru") -> Language:
    code = (lang_code or "").lower()
    if code.startswith("ru"):
        return Language.RU
    if code.startswith("en"):
        return Language.EN
    try:
        return Language(default)
    except ValueError:
        return Language.RU


async def get_user_by_tg_id(session: AsyncSession, tg_id: int) -> User | None:
    return await session.scalar(select(User).where(User.tg_id == tg_id))


async def get_user_by_id(session: AsyncSession, user_id: int) -> User | None:
    return await session.get(User, user_id)


async def _unique_ref_code(session: AsyncSession) -> str:
    for _ in range(20):
        code = _random_code(REF_ALPHABET, 8)
        exists = await session.scalar(select(User.id).where(User.referral_code == code))
        if not exists:
            return code
    # Practically unreachable, but keep the code unique anyway.
    return _random_code(REF_ALPHABET, 14)


async def get_or_create_user(
    session: AsyncSession, tg_user: Any, default_language: str = "ru"
) -> tuple[User, bool]:
    user = await get_user_by_tg_id(session, tg_user.id)
    if user is not None:
        changed = False
        if user.username != tg_user.username:
            user.username = tg_user.username
            changed = True
        if user.first_name != (tg_user.first_name or ""):
            user.first_name = tg_user.first_name or ""
            changed = True
        if changed:
            await session.flush()
        return user, False

    user = User(
        tg_id=tg_user.id,
        username=tg_user.username,
        first_name=tg_user.first_name or "",
        language=_guess_language(getattr(tg_user, "language_code", None), default_language),
        referral_code=await _unique_ref_code(session),
    )
    session.add(user)
    await session.flush()
    return user, True


async def apply_referral(session: AsyncSession, user: User, code: str) -> bool:
    if user.referred_by_id is not None:
        return False
    referrer = await session.scalar(select(User).where(User.referral_code == code))
    if referrer is None or referrer.id == user.id:
        return False
    user.referred_by_id = referrer.id
    await session.flush()
    return True


async def referral_stats(session: AsyncSession, user_id: int) -> tuple[int, Decimal]:
    invited = (
        await session.scalar(
            select(func.count()).select_from(User).where(User.referred_by_id == user_id)
        )
        or 0
    )
    earned = await session.scalar(
        select(func.coalesce(func.sum(ReferralReward.amount), 0)).where(
            ReferralReward.referrer_id == user_id,
            ReferralReward.status == "paid",
        )
    )
    return int(invited), Decimal(str(earned or 0))


async def get_wallet(session: AsyncSession, user_id: int) -> Wallet | None:
    return await session.scalar(
        select(Wallet)
        .where(Wallet.user_id == user_id, Wallet.is_active.is_(True))
        .order_by(Wallet.id.desc())
    )


async def upsert_wallet(
    session: AsyncSession, user_id: int, address: str, network: str = "TON"
) -> Wallet:
    wallet = await get_wallet(session, user_id)
    if wallet is None:
        wallet = Wallet(user_id=user_id, address=address, network=network)
        session.add(wallet)
    else:
        wallet.address = address
        wallet.network = network
    await session.flush()
    return wallet


async def get_requisite(
    session: AsyncSession, user_id: int, method: PaymentMethod
) -> Requisite | None:
    return await session.scalar(
        select(Requisite).where(
            Requisite.user_id == user_id,
            Requisite.method == method,
            Requisite.is_active.is_(True),
        )
    )


async def upsert_requisite(
    session: AsyncSession,
    user_id: int,
    method: PaymentMethod,
    details: dict[str, Any],
) -> Requisite:
    requisite = await get_requisite(session, user_id, method)
    if requisite is None:
        requisite = Requisite(user_id=user_id, method=method, details=details)
        session.add(requisite)
    else:
        requisite.details = details
        requisite.is_active = True
    await session.flush()
    return requisite


async def get_guarantor_requisite(
    session: AsyncSession, method: PaymentMethod
) -> GuarantorRequisite | None:
    return await session.scalar(
        select(GuarantorRequisite).where(
            GuarantorRequisite.method == method,
            GuarantorRequisite.is_active.is_(True),
        )
    )


async def upsert_guarantor_requisite(
    session: AsyncSession, method: PaymentMethod, details: dict[str, Any]
) -> GuarantorRequisite:
    requisite = await get_guarantor_requisite(session, method)
    if requisite is None:
        requisite = GuarantorRequisite(method=method, details=details)
        session.add(requisite)
    else:
        requisite.details = details
        requisite.is_active = True
    await session.flush()
    return requisite


async def _unique_deal_code(session: AsyncSession) -> str:
    for _ in range(20):
        code = _random_code(DEAL_ALPHABET, 6)
        exists = await session.scalar(select(Deal.id).where(Deal.code == code))
        if not exists:
            return code
    return _random_code(DEAL_ALPHABET, 10)


async def create_deal(
    session: AsyncSession,
    *,
    creator: User,
    role: DealRole,
    gift_slug: str,
    method: PaymentMethod,
    amount: Decimal,
    fee: Decimal,
    lifetime_hours: int = 24,
) -> Deal:
    creator_requisite = await get_requisite(session, creator.id, method)
    guarantor = await get_guarantor_requisite(session, method)

    deal = Deal(
        code=await _unique_deal_code(session),
        creator_id=creator.id,
        creator_role=role,
        buyer_id=creator.id if role is DealRole.BUYER else None,
        seller_id=creator.id if role is DealRole.SELLER else None,
        buyer_requisite_id=(
            creator_requisite.id if role is DealRole.BUYER and creator_requisite else None
        ),
        seller_requisite_id=(
            creator_requisite.id if role is DealRole.SELLER and creator_requisite else None
        ),
        gift_slug=gift_slug,
        gift_url=gift_url(gift_slug),
        method=method,
        amount=amount,
        fee=fee,
        currency=method.currency,
        status=DealStatus.WAITING_COUNTERPARTY,
        guarantor_details=guarantor.details if guarantor else None,
        expires_at=datetime.now(timezone.utc) + timedelta(hours=lifetime_hours),
    )
    session.add(deal)
    await session.flush()
    await log_event(session, deal.id, creator.id, "deal_created", {"role": role.value})
    return deal


async def get_deal_by_code(session: AsyncSession, code: str) -> Deal | None:
    code = (code or "").strip().upper()
    stmt = (
        select(Deal)
        .where(Deal.code == code)
        .options(selectinload(Deal.buyer), selectinload(Deal.seller))
        .execution_options(populate_existing=True)
    )
    return await session.scalar(stmt)


async def join_deal(
    session: AsyncSession, deal: Deal, user: User
) -> DealRole | None:
    existing = deal.participant_role(user.id)
    if existing is not None:
        return existing
    if deal.buyer_id is not None and deal.seller_id is not None:
        return None

    role = deal.creator_role.opposite
    requisite = await get_requisite(session, user.id, deal.method)
    if role is DealRole.BUYER:
        deal.buyer_id = user.id
        deal.buyer_requisite_id = requisite.id if requisite else None
    else:
        deal.seller_id = user.id
        deal.seller_requisite_id = requisite.id if requisite else None

    if deal.status is DealStatus.WAITING_COUNTERPARTY:
        deal.status = DealStatus.WAITING_GIFT
    await session.flush()
    await log_event(session, deal.id, user.id, "participant_joined", {"role": role.value})
    return role


async def log_event(
    session: AsyncSession,
    deal_id: int,
    actor_id: int | None,
    kind: str,
    payload: dict[str, Any] | None = None,
) -> None:
    session.add(
        DealEvent(
            deal_id=deal_id,
            actor_id=actor_id,
            kind=kind,
            payload=payload or {},
        )
    )
    await session.flush()


async def set_deal_status(
    session: AsyncSession,
    deal: Deal,
    status: DealStatus,
    *,
    actor_id: int | None = None,
    kind: str | None = None,
    payload: dict[str, Any] | None = None,
) -> None:
    deal.status = status
    now = datetime.now(timezone.utc)
    if status is DealStatus.GIFT_HELD and deal.gift_received_at is None:
        deal.gift_received_at = now
    if status is DealStatus.PAID and deal.paid_at is None:
        deal.paid_at = now
    if status is DealStatus.COMPLETED and deal.completed_at is None:
        deal.completed_at = now
    await session.flush()
    await log_event(
        session,
        deal.id,
        actor_id,
        kind or f"status_{status.value}",
        payload or {},
    )


async def mark_gift_received(
    session: AsyncSession,
    deal: Deal,
    *,
    actor_id: int | None = None,
) -> None:
    """Отмечает подарок полученным, не меняя текущий статус сделки."""
    if deal.gift_received_at is None:
        deal.gift_received_at = datetime.now(timezone.utc)
    await session.flush()
    await log_event(
        session,
        deal.id,
        actor_id,
        "gift_marked_sent",
        {"status": deal.status.value},
    )


async def record_gift_deposit(
    session: AsyncSession,
    *,
    sender_id: int | None,
    sender_username: str | None,
    gift_id: int | None,
    gift_slug: str | None,
    unique_id: str | None,
    tg_message_id: int | None,
    raw: dict[str, Any],
) -> GiftDeposit:
    deposit = GiftDeposit(
        sender_id=sender_id,
        sender_username=sender_username,
        gift_id=gift_id,
        gift_slug=gift_slug,
        unique_id=unique_id,
        tg_message_id=tg_message_id,
        raw=raw,
        status="received",
    )
    session.add(deposit)
    await session.flush()
    return deposit


async def find_deal_for_gift(
    session: AsyncSession, sender_id: int | None, gift_slug: str | None
) -> Deal | None:
    deals = (
        await session.scalars(
            select(Deal)
            .where(Deal.status == DealStatus.WAITING_GIFT)
            .order_by(Deal.created_at.desc())
            .execution_options(populate_existing=True)
        )
    ).all()
    if not deals:
        return None

    if gift_slug:
        slug_matches = [d for d in deals if d.gift_slug.lower() == gift_slug.lower()]
        if len(slug_matches) == 1:
            return slug_matches[0]
        if len(slug_matches) > 1 and sender_id is not None:
            for deal in slug_matches:
                if deal.seller and deal.seller.tg_id == sender_id:
                    return deal
            return None

    if sender_id is not None:
        sender_matches = [
            d for d in deals if d.seller and d.seller.tg_id == sender_id
        ]
        if len(sender_matches) == 1:
            return sender_matches[0]
    return None


async def event_exists(session: AsyncSession, deal_id: int, kind: str) -> bool:
    return (
        await session.scalar(
            select(DealEvent.id).where(
                DealEvent.deal_id == deal_id, DealEvent.kind == kind
            )
        )
    ) is not None


async def list_ton_deals_for_watch(session: AsyncSession) -> list[Deal]:
    return list(
        await session.scalars(
            select(Deal)
            .where(
                Deal.method == PaymentMethod.TON,
                Deal.status.in_([DealStatus.GIFT_HELD, DealStatus.WAITING_PAYMENT]),
            )
            .options(selectinload(Deal.buyer), selectinload(Deal.seller))
            .order_by(Deal.created_at.desc())
        )
    )


async def count_users(session: AsyncSession) -> int:
    return int(await session.scalar(select(func.count()).select_from(User)) or 0)


async def count_deals(session: AsyncSession) -> int:
    return int(await session.scalar(select(func.count()).select_from(Deal)) or 0)


async def count_active_deals(session: AsyncSession) -> int:
    return int(
        await session.scalar(
            select(func.count())
            .select_from(Deal)
            .where(Deal.status.notin_([DealStatus.COMPLETED, DealStatus.CANCELLED]))
        )
        or 0
    )

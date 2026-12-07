from __future__ import annotations

import asyncio
import json
import logging
from typing import Any

from aiogram import Bot
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker
from telethon import TelegramClient, events
from telethon.sessions import StringSession

from app.bot.i18n import Translator
from app.config import Settings, get_settings
from app.db.models import DealStatus
from app.db.repositories import (
    find_deal_for_gift,
    record_gift_deposit,
    set_deal_status,
)
from app.services.notifications import notify_admins, notify_status
from app.utils.proxy import parse_proxy_url

logger = logging.getLogger(__name__)


def _to_jsonable(value: Any) -> dict[str, Any]:
    try:
        data = value.to_dict() if hasattr(value, "to_dict") else value
        return json.loads(json.dumps(data, default=str))
    except Exception:  # pragma: no cover - defensive
        return {"repr": repr(value)}


def _first_str(*values: Any) -> str | None:
    for value in values:
        if isinstance(value, str) and value:
            return value
    return None


class GiftAccountService:
    """Listens to the guarantor account (@GeoBank_Bot) for incoming gifts.

    Incoming unique gifts are stored in `gift_deposits` and matched to deals
    that are waiting for a gift. Releasing a gift to the buyer is confirmed
    manually from the admin panel in the MVP; this class is the single place
    to add automatic transfer once the TL layer is verified on the live account.
    """

    def __init__(
        self,
        settings: Settings,
        session_factory: async_sessionmaker[AsyncSession],
        bot: Bot,
    ) -> None:
        self.settings = settings
        self.session_factory = session_factory
        self.bot = bot
        self.client: TelegramClient | None = None
        self._runner: asyncio.Task | None = None

    async def start(self) -> None:
        if not self.settings.gift_account_configured:
            logger.warning(
                "Gift account is not configured (TELEGRAM_API_ID / HASH / SESSION). "
                "Incoming gifts will not be tracked."
            )
            return

        client = TelegramClient(
            StringSession(self.settings.gift_account_session.get_secret_value()),
            self.settings.telegram_api_id,
            self.settings.telegram_api_hash.get_secret_value(),
            proxy=parse_proxy_url(self.settings.proxy_url),
        )
        await client.connect()
        if not await client.is_user_authorized():
            logger.error("Gift account session is not authorized. Run scripts/gift_login.py again.")
            await client.disconnect()
            return

        me = await client.get_me()
        logger.info("Gift account connected: @%s (id=%s)", me.username, me.id)
        client.add_event_handler(self._on_new_message, events.NewMessage(incoming=True))
        self.client = client
        self._runner = asyncio.create_task(client.run_until_disconnected())
        self._runner.add_done_callback(self._runner_done)

    def _runner_done(self, task: asyncio.Task) -> None:
        if task.cancelled():
            return
        exc = task.exception()
        if exc is not None:
            logger.error("Gift account listener stopped: %s", exc)

    async def stop(self) -> None:
        if self.client is not None:
            await self.client.disconnect()
        if self._runner is not None and not self._runner.done():
            self._runner.cancel()

    async def _on_new_message(self, event: events.NewMessage.Event) -> None:
        action = getattr(event.message, "action", None)
        if action is None:
            return
        class_name = type(action).__name__.lower()
        if "gift" not in class_name and not hasattr(action, "gift"):
            return

        try:
            await self._handle_gift(event, action)
        except Exception:
            logger.exception("Failed to process incoming gift")

    async def _handle_gift(self, event: events.NewMessage.Event, action: Any) -> None:
        gift = getattr(action, "gift", None)
        unique = getattr(action, "unique_gift", None)
        if unique is None:
            unique = getattr(gift, "unique_gift", None)

        gift_slug = _first_str(
            getattr(gift, "slug", None),
            getattr(gift, "short_name", None),
            getattr(gift, "name", None),
            getattr(gift, "title", None),
        )
        gift_id = getattr(gift, "id", None)
        unique_id = getattr(unique, "id", None) if unique is not None else None

        sender = await event.get_sender()
        sender_id = getattr(sender, "id", None)
        sender_username = getattr(sender, "username", None)

        raw = _to_jsonable(action)
        logger.info(
            "Incoming gift: sender=%s slug=%s gift_id=%s unique_id=%s",
            sender_username,
            gift_slug,
            gift_id,
            unique_id,
        )

        async with self.session_factory() as session:
            deposit = await record_gift_deposit(
                session,
                sender_id=sender_id,
                sender_username=sender_username,
                gift_id=gift_id,
                gift_slug=gift_slug,
                unique_id=unique_id,
                tg_message_id=getattr(event.message, "id", None),
                raw=raw,
            )

            deal = await find_deal_for_gift(session, sender_id, gift_slug)
            if deal is None:
                deposit.status = "unmatched"
                await session.commit()
                logger.warning(
                    "Gift deposit is not matched to any deal (sender=@%s, slug=%s). "
                    "Link it manually from the admin panel.",
                    sender_username,
                    gift_slug,
                )
                return

            deposit.deal_id = deal.id
            deposit.status = "matched"
            await set_deal_status(
                session,
                deal,
                DealStatus.GIFT_HELD,
                actor_id=None,
                kind="gift_received",
                payload={"deposit_id": deposit.id},
            )
            await session.commit()
            await notify_status(self.bot, deal, DealStatus.GIFT_HELD)
            admin_t = Translator(get_settings().default_language)
            await notify_admins(
                self.bot,
                admin_t("admin.notify_gift_received", code=deal.code),
            )

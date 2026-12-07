from __future__ import annotations

import re

GIFT_LINK_RE = re.compile(
    r"(?:https?://)?(?:www\.)?t(?:elegram)?\.me/nft/([A-Za-z0-9_\-]{2,80})",
    re.IGNORECASE,
)
SLUG_RE = re.compile(r"^[A-Za-z0-9_\-]{2,80}$")


def parse_gift_slug(text: str | None) -> str | None:
    if not text:
        return None
    match = GIFT_LINK_RE.search(text.strip())
    if not match:
        return None
    slug = match.group(1)
    if not SLUG_RE.match(slug):
        return None
    return slug


def gift_url(slug: str) -> str:
    return f"https://t.me/nft/{slug}"


def deal_invite_link(bot_username: str, code: str) -> str:
    return f"https://t.me/{bot_username}?start=deal_{code}"


def referral_link(bot_username: str, code: str) -> str:
    return f"https://t.me/{bot_username}?start=ref_{code}"

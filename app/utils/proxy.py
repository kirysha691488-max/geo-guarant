from __future__ import annotations

from urllib.parse import unquote, urlparse


def parse_proxy_url(url: str | None) -> dict | None:
    """Convert socks5://user:pass@host:port into a Telethon proxy dict."""
    if not url:
        return None
    raw = url.strip()
    if not raw:
        return None
    if "://" not in raw:
        raw = "socks5://" + raw

    parsed = urlparse(raw)
    scheme = (parsed.scheme or "").lower()
    if scheme not in {"socks5", "socks4", "http", "https"}:
        return None
    if not parsed.hostname or not parsed.port:
        return None

    return {
        "proxy_type": "http" if scheme.startswith("http") else scheme,
        "addr": parsed.hostname,
        "port": int(parsed.port),
        "rdns": True,
        "username": unquote(parsed.username) if parsed.username else None,
        "password": unquote(parsed.password) if parsed.password else None,
    }


def mask_proxy_url(url: str | None) -> str:
    if not url:
        return "not set"
    parsed = urlparse(url if "://" in url else "socks5://" + url)
    host = parsed.hostname or "?"
    port = parsed.port or "?"
    auth = " (auth)" if parsed.username else ""
    return f"{parsed.scheme}://{host}:{port}{auth}"

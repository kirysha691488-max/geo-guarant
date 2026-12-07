"""Interactive login for the guarantor account (@GeoBank_Bot).

Usage:
    py scripts/gift_login.py

Prints a StringSession that must be stored in .env as GIFT_ACCOUNT_SESSION.
"""

import asyncio

from telethon import TelegramClient
from telethon.sessions import StringSession


async def main() -> None:
    api_id = int(input("TELEGRAM_API_ID: ").strip())
    api_hash = input("TELEGRAM_API_HASH: ").strip()

    client = TelegramClient(StringSession(), api_id, api_hash)
    await client.start()
    me = await client.get_me()
    print()
    print(f"Logged in as @{me.username} (id={me.id})")
    print("Add this line to .env:")
    print()
    print("GIFT_ACCOUNT_SESSION=" + client.session.save())
    await client.disconnect()


if __name__ == "__main__":
    asyncio.run(main())

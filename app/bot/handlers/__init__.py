from __future__ import annotations

from aiogram import Router

from app.bot.handlers import admin, common, deals, fallback, requisites, wallets


def setup_routers() -> Router:
    root = Router(name="root")
    root.include_router(admin.router)
    root.include_router(common.router)
    root.include_router(wallets.router)
    root.include_router(requisites.router)
    root.include_router(deals.router)
    root.include_router(fallback.router)
    return root

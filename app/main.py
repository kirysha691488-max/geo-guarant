from __future__ import annotations

import asyncio
import logging
import os

from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.client.session.aiohttp import AiohttpSession
from aiogram.enums import ParseMode
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.types import BotCommand
from aiohttp import web

from app.bot.handlers import setup_routers
from app.bot.middlewares import AppContextMiddleware
from app.config import get_settings
from app.db.session import create_engine, create_session_factory, init_models
from app.services.gift_account import GiftAccountService
from app.utils.proxy import mask_proxy_url

logger = logging.getLogger(__name__)


async def start_health_server(port: int) -> web.AppRunner:
    app = web.Application()

    async def health(_request: web.Request) -> web.Response:
        return web.Response(text="ok")

    app.router.add_get("/", health)
    app.router.add_get("/health", health)
    runner = web.AppRunner(app)
    await runner.setup()
    site = web.TCPSite(runner, "0.0.0.0", port)
    await site.start()
    return runner


async def main() -> None:
    settings = get_settings()
    logging.basicConfig(
        level=getattr(logging, settings.log_level.upper(), logging.INFO),
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    )

    engine = create_engine(settings.database_url)
    session_factory = create_session_factory(engine)
    await init_models(engine)
    logger.info("Database is ready")

    if settings.use_redis_fsm:
        from aiogram.fsm.storage.redis import RedisStorage

        storage = RedisStorage.from_url(settings.redis_url)
        logger.info("FSM storage: Redis")
    else:
        storage = MemoryStorage()
        logger.info("FSM storage: memory")

    bot = Bot(
        settings.bot_token.get_secret_value(),
        session=AiohttpSession(proxy=settings.proxy_url) if settings.proxy_url else None,
        default=DefaultBotProperties(
            parse_mode=ParseMode.HTML,
            link_preview_is_disabled=True,
        ),
    )
    dp = Dispatcher(storage=storage)

    middleware = AppContextMiddleware(session_factory, settings.default_language)
    dp.message.middleware(middleware)
    dp.callback_query.middleware(middleware)

    dp.include_router(setup_routers())

    gift_service = GiftAccountService(settings, session_factory, bot)
    await gift_service.start()

    await bot.set_my_commands(
        [
            BotCommand(command="start", description="Главное меню"),
            BotCommand(command="admin", description="Админ-панель"),
        ]
    )

    logger.info(
        "Bot is starting (brand=%s, proxy=%s)",
        settings.brand_name,
        mask_proxy_url(settings.proxy_url),
    )
    port = int(os.environ.get("PORT", "0") or 0)
    health_runner: web.AppRunner | None = None
    if port:
        health_runner = await start_health_server(port)
        logger.info("Health server listening on 0.0.0.0:%s", port)
    try:
        await dp.start_polling(bot, allowed_updates=dp.resolve_used_update_types())
    finally:
        if health_runner is not None:
            await health_runner.cleanup()
        await gift_service.stop()
        await bot.session.close()
        await engine.dispose()


if __name__ == "__main__":
    asyncio.run(main())

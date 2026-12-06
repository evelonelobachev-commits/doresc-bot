import asyncio
import logging
import os
import sys

from aiohttp import web
from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.filters import CommandStart
from aiogram.types import (
    BotCommand,
    BotCommandScopeDefault,
    CallbackQuery,
    Message,
)

from config import MAINTENANCE_ALERT, MAINTENANCE_TEXT, settings

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger("locator_bot")

dp = Dispatcher()


@dp.message(CommandStart())
async def cmd_start(message: Message) -> None:
    await message.answer(MAINTENANCE_TEXT)


@dp.message()
async def any_message(message: Message) -> None:
    await message.answer(MAINTENANCE_TEXT)


@dp.callback_query()
async def any_callback(callback: CallbackQuery) -> None:
    await callback.answer(MAINTENANCE_ALERT, show_alert=True)


async def start_healthcheck_server() -> web.AppRunner | None:
    port_raw = os.getenv("PORT", "").strip()
    if not port_raw.isdigit():
        return None

    async def handle_health(_request: web.Request) -> web.Response:
        return web.Response(text="OK")

    app = web.Application()
    app.router.add_get("/", handle_health)
    runner = web.AppRunner(app)
    await runner.setup()
    site = web.TCPSite(runner, "0.0.0.0", int(port_raw))
    await site.start()
    logger.info("Healthcheck HTTP server pornit pe portul %s", port_raw)
    return runner


async def setup_bot_commands(bot: Bot) -> None:
    await bot.set_my_commands(
        commands=[
            BotCommand(command="start", description="Pornește botul"),
        ],
        scope=BotCommandScopeDefault(),
    )


async def main() -> None:
    if not settings.bot_token:
        logger.error("BOT_TOKEN lipsește din .env!")
        sys.exit(1)

    bot = Bot(
        token=settings.bot_token,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML),
    )
    await setup_bot_commands(bot)
    runner = await start_healthcheck_server()
    try:
        logger.info("Botul a pornit (mod mentenanță).")
        await dp.start_polling(bot)
    finally:
        if runner:
            await runner.cleanup()
        await bot.session.close()


if __name__ == "__main__":
    asyncio.run(main())

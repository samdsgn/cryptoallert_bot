"""Точка входа."""
import asyncio
import logging

from aiogram import Bot, Dispatcher
from aiogram.enums import ParseMode

from bot.config import BOT_TOKEN
from bot.database.engine import init_db
from bot.handlers import start, prices, alerts
from bot.middlewares.rate_limit import RateLimitMiddleware
from bot.services.checker import run_checker

import os
os.makedirs("logs", exist_ok=True)
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    handlers=[logging.StreamHandler(), logging.FileHandler("logs/bot.log")],
)


async def main():
    await init_db()
    bot = Bot(token=BOT_TOKEN)
    dp = Dispatcher()
    dp.include_router(start.router)
    dp.include_router(prices.router)
    dp.include_router(alerts.router)
    dp.message.middleware(RateLimitMiddleware())
    asyncio.create_task(run_checker(bot))
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())

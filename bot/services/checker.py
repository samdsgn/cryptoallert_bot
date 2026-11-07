"""Фоновый чекер алертов."""
import asyncio
import logging

from sqlalchemy import select
from bot.database.engine import SessionLocal
from bot.database.models import Alert
from bot.services.prices import get_price
from bot.services.charts import generate_chart
from aiogram.types import FSInputFile
from bot.config import CHECK_INTERVAL

logger = logging.getLogger(__name__)


async def check_once(bot):
    async with SessionLocal() as s:
        res = await s.execute(select(Alert).where(Alert.active == True))
        alerts = res.scalars().all()
    for a in alerts:
        try:
            price = await get_price(a.asset, a.exchange)
        except Exception as e:
            logger.warning("price fetch failed %s %s: %s", a.asset, a.exchange, e)
            continue
        triggered = False
        if a.condition == "above" and price >= a.target:
            triggered = True
        elif a.condition == "below" and price <= a.target:
            triggered = True
        elif a.condition == "change":
            try:
                from bot.services.charts import fetch_klines
                times, closes = await fetch_klines(a.asset, a.exchange, interval="1h", limit=a.period_hours + 1)
                if len(closes) >= 2:
                    old_price = closes[0]
                    change_pct = (price - old_price) / old_price * 100
                    if a.target >= 0 and change_pct >= a.target:
                        triggered = True
                    elif a.target < 0 and change_pct <= a.target:
                        triggered = True
            except Exception as e:
                logger.warning("change calc failed: %s", e)
        if triggered:
            try:
                op = ">" if a.condition == "above" else "<"
                await bot.send_message(
                    a.user_id,
                    f"🔔 Алерт #{a.id}: {a.asset} {op} ${a.target:,.2f}\n"
                    f"Текущая цена: ${price:,.2f} ({a.exchange})",
                )
                try:
                    chart = await generate_chart(a.asset, a.exchange)
                    await bot.send_photo(a.user_id, photo=FSInputFile(chart), caption=f"{a.asset} 24h")
                except Exception as e:
                    logger.warning("chart send failed: %s", e)
            except Exception as e:
                logger.warning("send failed: %s", e)
            async with SessionLocal() as s:
                al = await s.get(Alert, a.id)
                if al:
                    al.active = False
                    al.triggered = True
                    await s.commit()


async def run_checker(bot):
    logger.info("Checker started, interval=%s", CHECK_INTERVAL)
    while True:
        try:
            await check_once(bot)
        except Exception as e:
            logger.exception("checker error: %s", e)
        await asyncio.sleep(CHECK_INTERVAL)

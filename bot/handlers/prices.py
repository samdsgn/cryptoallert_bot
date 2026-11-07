"""Цены."""
from aiogram import Router, F
from aiogram.filters import Command
from aiogram.types import Message, CallbackQuery
from aiogram.types import FSInputFile

from bot.services.prices import get_all_prices
from bot.services.charts import generate_chart
from bot.config import TOP_ASSETS
from bot.keyboards.main import assets_kb

router = Router()


@router.message(Command("price"))
async def cmd_price(message: Message):
    parts = message.text.split()
    if len(parts) == 1:
        await message.answer("Выбери ассет:", reply_markup=assets_kb())
        return
    asset = parts[1].upper()
    if asset not in TOP_ASSETS:
        await message.answer(f"Доступные: {', '.join(TOP_ASSETS)}", reply_markup=assets_kb())
        return
    await _send_price(message, asset)


@router.message(F.text == "💰 Цены")
async def btn_prices(message: Message):
    await message.answer("Выбери ассет:", reply_markup=assets_kb())


@router.callback_query(F.data.startswith("asset_"))
async def cb_asset(callback: CallbackQuery):
    asset = callback.data.split("_", 1)[1]
    await callback.answer()
    await _send_price(callback.message, asset)


async def _send_price(target, asset):
    prices = await get_all_prices(asset)
    lines = [f"💰 {asset}:"]
    for ex, p in prices.items():
        lines.append(f"  {ex}: ${p:,.2f}" if p else f"  {ex}: недоступно")
    await target.answer("\n".join(lines))
    try:
        chart = await generate_chart(asset)
        await target.answer_photo(photo=FSInputFile(chart), caption=f"{asset} 24h")
    except Exception as e:
        pass

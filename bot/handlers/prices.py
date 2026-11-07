"""Цены."""
from aiogram import Router, F
from aiogram.filters import Command
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton

from bot.services.prices import get_all_prices
from bot.config import TOP_ASSETS
from bot.services.charts import generate_chart
from aiogram.types import FSInputFile

router = Router()


async def _max_price(asset):
    prices = await get_all_prices(asset)
    valid = [p for p in prices.values() if p]
    return max(valid) if valid else None, prices


@router.message(Command("price"))
async def cmd_price(message: Message):
    await message.answer("Выберете валюту", reply_markup=await _assets_kb_with_prices())


@router.message(F.text == "💰 Цены")
async def btn_prices(message: Message):
    await message.answer("Выберете валюту", reply_markup=await _assets_kb_with_prices())


@router.callback_query(F.data.startswith("asset_"))
async def cb_asset(callback: CallbackQuery):
    asset = callback.data.split("_", 1)[1]
    await callback.answer()
    prices = await get_all_prices(asset)
    lines = [f"💰 {asset}:"]
    for ex, p in prices.items():
        lines.append(f"  {ex}: ${p:,.2f}" if p else f"  {ex}: недоступно")
    valid = [p for p in prices.values() if p]
    if valid:
        lines.append(f"  max: ${max(valid):,.2f}  min: ${min(valid):,.2f}")
    await callback.message.answer("\n".join(lines))
    try:
        chart = await generate_chart(asset)
        await callback.message.answer_photo(photo=FSInputFile(chart), caption=f"{asset} 24h")
    except Exception:
        pass


async def _assets_kb_with_prices():
    import asyncio
    async def fetch(asset):
        mx, _ = await _max_price(asset)
        label = f"{asset} — ${mx:,.2f}" if mx else asset
        return InlineKeyboardButton(text=label, callback_data=f"asset_{asset}")
    buttons = await asyncio.gather(*[fetch(a) for a in TOP_ASSETS])
    return InlineKeyboardMarkup(inline_keyboard=[[b] for b in buttons])

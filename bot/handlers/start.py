"""Стартовый хендлер."""
from aiogram import Router, F
from aiogram.filters import CommandStart, Command
from aiogram.types import Message
from bot.keyboards.main import main_menu_reply_kb

router = Router()


@router.message(CommandStart())
async def cmd_start(message: Message):
    await message.answer(
        "👋 Привет! Я бот для крипто-алертов.\n\n"
        "Следи за ценами топ-5 криптовалют и получай уведомления.\n"
        "Используй кнопки ниже или команды.",
        reply_markup=main_menu_reply_kb(),
    )


@router.message(F.text == "❓ Помощь")
@router.message(Command("help"))
async def cmd_help(message: Message):
    await message.answer(
        "📋 Как пользоваться:\n\n"
        "💰 Цены — курс валют по биржам\n"
        "➕ Создать алерт — новый алерт\n"
        "📊 Мои алерты — список и удаление\n\n"
        "Ассеты: BTC ETH SOL XRP BNB\n"
        "Биржи: Binance, Bybit, OKX"
    )

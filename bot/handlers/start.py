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
        "📋 Команды:\n"
        "/price <asset> — текущая цена\n"
        "/alert <asset> > <price> — алерт при превышении\n"
        "/alert <asset> < <price> — алерт при падении\n"
        "/myalerts — мои алерты\n"
        "/delalert <id> — удалить алерт\n\n"
        "Ассеты: BTC ETH SOL XRP BNB"
    )

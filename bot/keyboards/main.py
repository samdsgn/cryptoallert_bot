"""Клавиатуры."""
from aiogram.types import ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton
from bot.config import TOP_ASSETS


def main_menu_reply_kb() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="💰 Цены"), KeyboardButton(text="📊 Мои алерты")],
            [KeyboardButton(text="➕ Создать алерт"), KeyboardButton(text="❓ Помощь")],
        ],
        resize_keyboard=True,
        input_field_placeholder="Выберите раздел...",
    )


def assets_kb() -> InlineKeyboardMarkup:
    rows = [[InlineKeyboardButton(text=a, callback_data=f"asset_{a}")] for a in TOP_ASSETS]
    return InlineKeyboardMarkup(inline_keyboard=rows)


def back_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="← Назад", callback_data="main_menu")]
    ])

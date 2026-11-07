"""Управление алертами."""
from aiogram import Router, F
from aiogram.filters import Command
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton

from sqlalchemy import select, func
from bot.database.engine import SessionLocal
from bot.database.models import Alert, User
from bot.config import TOP_ASSETS, MAX_ALERTS_PER_USER

router = Router()


async def _ensure_user(user):
    async with SessionLocal() as s:
        u = await s.get(User, user.id)
        if not u:
            s.add(User(id=user.id, username=user.username))
            await s.commit()


@router.message(F.text == "➕ Создать алерт")
async def btn_create_alert(message: Message):
    await _ensure_user(message.from_user)
    await message.answer(
        "Создать алерт:\n"
        "/alert BTC > 60000\n"
        "/alert ETH < 3000\n\n"
        "Ассеты: " + ", ".join(TOP_ASSETS)
    )


@router.message(Command("alert"))
async def cmd_alert(message: Message):
    await _ensure_user(message.from_user)
    parts = message.text.split()
    if len(parts) < 4:
        await message.answer("Формат: /alert BTC > 60000  или  /alert BTC change 24h > 5")
        return
    asset = parts[1].upper()
    if asset not in TOP_ASSETS:
        await message.answer(f"Доступные: {', '.join(TOP_ASSETS)}")
        return

    # change alert: /alert BTC change 24h > 5
    if parts[2].lower() == "change":
        if len(parts) < 6:
            await message.answer("Формат: /alert BTC change 24h > 5")
            return
        period_str = parts[3].lower().replace("h", "")
        try:
            period = int(period_str)
        except ValueError:
            await message.answer("Период: 1h, 8h, 12h, 24h")
            return
        if period not in (1, 8, 12, 24):
            await message.answer("Период: 1, 8, 12 или 24 часа")
            return
        op = parts[4]
        try:
            pct = float(parts[5])
        except ValueError:
            await message.answer("Процент должен быть числом")
            return
        if op not in (">", "<"):
            await message.answer("Оператор: > или <")
            return
        condition = "change"
        target = pct
        extra = period
        label = f"{asset} изменение {period}h {op} {pct}%"
    else:
        op = parts[2]
        try:
            price = float(parts[3])
        except ValueError:
            await message.answer("Цена должна быть числом")
            return
        if op not in (">", "<"):
            await message.answer("Оператор: > или <")
            return
        condition = "above" if op == ">" else "below"
        target = price
        extra = None
        label = f"{asset} {op} ${price:,.2f}"

    async with SessionLocal() as s:
        cnt = (await s.execute(
            select(func.count()).select_from(Alert).where(Alert.user_id == message.from_user.id, Alert.active == True)
        )).scalar()
        if cnt >= MAX_ALERTS_PER_USER:
            await message.answer(f"Лимит {MAX_ALERTS_PER_USER} активных алертов. Удали один: /myalerts")
            return
        a = Alert(user_id=message.from_user.id, asset=asset, exchange="binance",
                  condition=condition, target=target, period_hours=extra)
        s.add(a)
        await s.commit()
        await s.refresh(a)
        await message.answer(f"✅ Алерт #{a.id}: {label}")


@router.message(Command("myalerts"))
@router.message(F.text == "📊 Мои алерты")
async def cmd_myalerts(message: Message):
    await _ensure_user(message.from_user)
    async with SessionLocal() as s:
        res = await s.execute(
            select(Alert).where(Alert.user_id == message.from_user.id, Alert.active == True)
        )
        alerts = res.scalars().all()
    if not alerts:
        await message.answer("У тебя нет активных алертов.")
        return
    lines = ["📊 Твои алерты:"]
    kb_rows = []
    for a in alerts:
        if a.condition == "change":
            op = ">" if a.target >= 0 else "<"
            lines.append(f"#{a.id} {a.asset} change {a.period_hours}h {op} {a.target}% ({a.exchange})")
        else:
            op = ">" if a.condition == "above" else "<"
            lines.append(f"#{a.id} {a.asset} {op} ${a.target:,.2f} ({a.exchange})")
        kb_rows.append([InlineKeyboardButton(text=f"🗑 Удалить #{a.id}", callback_data=f"delalert_{a.id}")])
    await message.answer("\n".join(lines), reply_markup=InlineKeyboardMarkup(inline_keyboard=kb_rows))


@router.callback_query(F.data.startswith("delalert_"))
async def cb_delalert(callback: CallbackQuery):
    aid = int(callback.data.split("_", 1)[1])
    async with SessionLocal() as s:
        a = await s.get(Alert, aid)
        if a and a.user_id == callback.from_user.id:
            a.active = False
            await s.commit()
            await callback.answer("Удалено")
            await callback.message.edit_text(f"🗑 Алерт #{aid} удалён.")
        else:
            await callback.answer("Не найден", show_alert=True)


@router.message(Command("delalert"))
async def cmd_delalert(message: Message):
    parts = message.text.split()
    if len(parts) < 2:
        await message.answer("Формат: /delalert <id>")
        return
    try:
        aid = int(parts[1])
    except ValueError:
        await message.answer("id должен быть числом")
        return
    async with SessionLocal() as s:
        a = await s.get(Alert, aid)
        if a and a.user_id == message.from_user.id:
            a.active = False
            await s.commit()
            await message.answer(f"🗑 Алерт #{aid} удалён.")
        else:
            await message.answer("Алерт не найден.")

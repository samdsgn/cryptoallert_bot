"""Конфигурация бота."""
import os
from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN", "")
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite+aiosqlite:///./data/cryptoallert.db")
CHECK_INTERVAL = int(os.getenv("CHECK_INTERVAL", "30"))

TOP_ASSETS = ["BTC", "ETH", "SOL", "XRP", "BNB"]

EXCHANGES = ["binance", "bybit", "okx"]

MAX_ALERTS_PER_USER = 3

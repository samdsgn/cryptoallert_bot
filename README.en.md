# cryptoallert_bot

[Русский](README.md) · **English**

Telegram bot for crypto alerts: top-5 assets (BTC, ETH, SOL, XRP, BNB), prices from Binance/Bybit/OKX, notifications when a price level or a percentage change over 1/8/12/24 h is hit, plus candlestick mini-charts.

![avatar](assets/avatar.jpg)

## Features

- **Prices** — live rates from three exchanges (Binance, Bybit, OKX) with max/min comparison
- **Price alerts** — notify when the price goes above or below a level
- **Change alerts** — notify when the price moves X% over 1/8/12/24 hours
- **Mini-charts** — OHLC candlesticks for 24 hours
- **Alert management** — list, delete, limit of 3 active alerts per user
- **Anti-spam** — rate limit (20 requests / 60 s)
- **Buttons** — reply keyboard and inline selectors

## Stack
Python 3.12, aiogram 3, SQLAlchemy + aiosqlite, matplotlib, Docker.

## Run
```bash
docker compose up -d --build
```

Bot: @cryptosamallert_bot

"""Генерация мини-графиков."""
import aiohttp
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import os
from datetime import datetime

CHART_DIR = "/tmp/cryptoallert_charts"
os.makedirs(CHART_DIR, exist_ok=True)


async def fetch_klines(asset, exchange="binance", interval="1h", limit=24):
    url = f"https://api.binance.com/api/v3/klines?symbol={asset}USDT&interval={interval}&limit={limit}"
    async with aiohttp.ClientSession() as s:
        async with s.get(url, timeout=aiohttp.ClientTimeout(total=15)) as r:
            data = await r.json()
    closes = [float(c[4]) for c in data]
    times = [datetime.fromtimestamp(c[0] / 1000) for c in data]
    return times, closes


async def generate_chart(asset, exchange="binance") -> str:
    times, closes = await fetch_klines(asset, exchange)
    fig, ax = plt.subplots(figsize=(6, 3))
    ax.plot(times, closes, color="#f7931a", linewidth=2)
    ax.fill_between(times, closes, alpha=0.15, color="#f7931a")
    ax.set_title(f"{asset} — 24h ({exchange})", fontsize=12)
    ax.grid(True, alpha=0.3)
    fig.autofmt_xdate()
    path = os.path.join(CHART_DIR, f"{asset}_{exchange}.png")
    fig.savefig(path, dpi=100, bbox_inches="tight")
    plt.close(fig)
    return path

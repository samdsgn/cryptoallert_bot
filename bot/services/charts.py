"""Генерация мини-графиков (свечи)."""
import aiohttp
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
import os
from datetime import datetime

CHART_DIR = "/tmp/cryptoallert_charts"
os.makedirs(CHART_DIR, exist_ok=True)


async def fetch_klines(asset, exchange="binance", interval="1h", limit=24):
    url = f"https://api.binance.com/api/v3/klines?symbol={asset}USDT&interval={interval}&limit={limit}"
    async with aiohttp.ClientSession() as s:
        async with s.get(url, timeout=aiohttp.ClientTimeout(total=15)) as r:
            data = await r.json()
    ohlc = []
    for c in data:
        ohlc.append({
            "t": datetime.fromtimestamp(c[0] / 1000),
            "o": float(c[1]), "h": float(c[2]),
            "l": float(c[3]), "c": float(c[4]),
        })
    return ohlc


async def generate_chart(asset, exchange="binance") -> str:
    ohlc = await fetch_klines(asset, exchange)
    fig, ax = plt.subplots(figsize=(7, 3.5))
    width = 0.03
    for d in ohlc:
        color = "#26a69a" if d["c"] >= d["o"] else "#ef5350"
        ax.plot([d["t"], d["t"]], [d["l"], d["h"]], color=color, linewidth=1)
        ax.add_patch(plt.Rectangle(
            (mdates.date2num(d["t"]) - width / 2, min(d["o"], d["c"])),
            width, abs(d["c"] - d["o"]), color=color, ec=color))
    ax.xaxis_date()
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%d %H:%M"))
    fig.autofmt_xdate()
    ax.set_title(f"{asset} — 24h ({exchange})", fontsize=11)
    ax.grid(True, alpha=0.3)
    # y-axis not from zero
    lows = [d["l"] for d in ohlc]
    highs = [d["h"] for d in ohlc]
    margin = (max(highs) - min(lows)) * 0.1
    ax.set_ylim(min(lows) - margin, max(highs) + margin)
    path = os.path.join(CHART_DIR, f"{asset}_{exchange}.png")
    fig.savefig(path, dpi=100, bbox_inches="tight")
    plt.close(fig)
    return path

"""Получение цен с бирж (публичные API, без ключей)."""
import aiohttp

BINANCE = "https://api.binance.com/api/v3/ticker/price?symbol={sym}USDT"
BYBIT = "https://api.bybit.com/v5/market/tickers?category=spot&symbol={sym}USDT"
OKX = "https://www.okx.com/api/v5/market/ticker?instId={sym}-USDT"


async def _get(session, url):
    async with session.get(url, timeout=aiohttp.ClientTimeout(total=10)) as r:
        return await r.json()


async def price_binance(session, asset):
    data = await _get(session, BINANCE.format(sym=asset))
    return float(data["price"])


async def price_bybit(session, asset):
    data = await _get(session, BYBIT.format(sym=asset))
    return float(data["result"]["list"][0]["lastPrice"])


async def price_okx(session, asset):
    data = await _get(session, OKX.format(sym=asset))
    return float(data["data"][0]["last"])


FETCHERS = {
    "binance": price_binance,
    "bybit": price_bybit,
    "okx": price_okx,
}


async def get_price(asset: str, exchange: str) -> float:
    async with aiohttp.ClientSession() as session:
        return await FETCHERS[exchange](session, asset)


async def get_all_prices(asset: str) -> dict:
    async with aiohttp.ClientSession() as session:
        out = {}
        for ex, fn in FETCHERS.items():
            try:
                out[ex] = await fn(session, asset)
            except Exception as e:
                out[ex] = None
        return out

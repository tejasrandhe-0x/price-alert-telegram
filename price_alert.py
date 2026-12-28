"""Price alerts for crypto, stocks, ETFs, FX and other listed products, sent to a Telegram DM.

Prices come from two public sources, no API keys needed:
  binance: crypto pairs such as BTCUSDT (Binance spot)
  yahoo:   stocks, ETFs, indices, FX and crypto from Yahoo Finance, with exchange suffixes
           such as AAPL, RELIANCE.NS (India), VOD.L (London), 7203.T (Tokyo), EURUSD=X

A symbol can be given as provider:symbol. Without a prefix, a Binance-style pair
(e.g. BTCUSDT) uses Binance and anything else uses Yahoo.

Setup:
    export TELEGRAM_BOT_TOKEN="123456:ABC..."   # from @BotFather
    export TELEGRAM_CHAT_ID="123456789"         # your chat id (message the bot first)

Usage:
    python3 price_alert.py BTCUSDT above 100000 AAPL below 150 yahoo:RELIANCE.NS above 3000
"""

import json
import os
import re
import sys
import time
import urllib.parse
import urllib.request

BINANCE_PRICE_URL = "https://api.binance.com/api/v3/ticker/price?symbol={}"
YAHOO_CHART_URL = "https://query1.finance.yahoo.com/v8/finance/chart/{}?interval=1m&range=1d"
TELEGRAM_URL = "https://api.telegram.org/bot{}/sendMessage"
POLL_SECONDS = 30
BINANCE_PATTERN = re.compile(r"[A-Z0-9]{2,20}(USDT|USDC|BUSD|FDUSD|BTC|ETH)")
USER_AGENT = {"User-Agent": "Mozilla/5.0"}  # Yahoo rejects requests without a browser-like agent.


def fetch_binance(symbol: str) -> float:
    with urllib.request.urlopen(BINANCE_PRICE_URL.format(symbol), timeout=10) as resp:
        return float(json.load(resp)["price"])


def fetch_yahoo(symbol: str) -> float:
    url = YAHOO_CHART_URL.format(urllib.parse.quote(symbol))
    req = urllib.request.Request(url, headers=USER_AGENT)
    with urllib.request.urlopen(req, timeout=10) as resp:
        body = json.load(resp)["chart"]
    if body.get("error") or not body.get("result"):
        raise ValueError(f"Yahoo has no price for {symbol}: {body.get('error')}")
    return float(body["result"][0]["meta"]["regularMarketPrice"])


PROVIDERS = {"binance": fetch_binance, "yahoo": fetch_yahoo}


def parse_symbol(raw: str) -> tuple[str, str]:
    """Return (provider, symbol) for a user-given symbol like BTCUSDT, AAPL or yahoo:RELIANCE.NS."""
    if ":" in raw:
        provider, symbol = raw.split(":", 1)
        provider = provider.lower()
    else:
        symbol = raw
        provider = "binance" if BINANCE_PATTERN.fullmatch(raw.upper()) else "yahoo"
    if provider not in PROVIDERS:
        raise SystemExit(f"unknown provider {provider!r}; use binance or yahoo")
    return provider, symbol.upper() if provider == "binance" else symbol


def send_telegram(token: str, chat_id: str, text: str) -> None:
    data = urllib.parse.urlencode({"chat_id": chat_id, "text": text}).encode()
    with urllib.request.urlopen(TELEGRAM_URL.format(token), data=data, timeout=10) as resp:
        resp.read()


def parse_alerts(args: list[str]) -> list[tuple[str, str, str, float]]:
    if not args or len(args) % 3 != 0:
        raise SystemExit("usage: price_alert.py SYMBOL above|below PRICE [SYMBOL above|below PRICE ...]")
    alerts = []
    for i in range(0, len(args), 3):
        provider, symbol = parse_symbol(args[i])
        direction, target = args[i + 1].lower(), float(args[i + 2])
        if direction not in ("above", "below"):
            raise SystemExit(f"direction must be 'above' or 'below', got {direction!r}")
        alerts.append((provider, symbol, direction, target))
    return alerts


def main() -> None:
    token = os.environ.get("TELEGRAM_BOT_TOKEN")
    chat_id = os.environ.get("TELEGRAM_CHAT_ID")
    if not token or not chat_id:
        raise SystemExit("set TELEGRAM_BOT_TOKEN and TELEGRAM_CHAT_ID")

    pending = parse_alerts(sys.argv[1:])
    print(f"watching {len(pending)} alert(s), checking every {POLL_SECONDS}s")

    while pending:
        remaining = []
        for provider, symbol, direction, target in pending:
            try:
                price = PROVIDERS[provider](symbol)
            except Exception as exc:  # network, API or unknown-symbol error: keep the alert and retry
                print(f"{provider}:{symbol}: price fetch failed ({exc})")
                remaining.append((provider, symbol, direction, target))
                continue
            hit = price > target if direction == "above" else price < target
            if hit:
                msg = f"{symbol} ({provider}) is {direction} {target:g}: now {price:g}"
                send_telegram(token, chat_id, msg)
                print("sent:", msg)
            else:
                remaining.append((provider, symbol, direction, target))
        pending = remaining
        if pending:
            time.sleep(POLL_SECONDS)


if __name__ == "__main__":
    main()

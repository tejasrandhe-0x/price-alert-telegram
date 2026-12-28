"""Price alerts sent to a Telegram DM.

Checks Binance public prices and messages you when a symbol crosses a target.

Setup:
    export TELEGRAM_BOT_TOKEN="123456:ABC..."   # from @BotFather
    export TELEGRAM_CHAT_ID="123456789"         # your chat id (message the bot first)

Usage:
    python3 price_alert.py BTCUSDT above 100000 ETHUSDT below 3000
"""

import json
import os
import sys
import time
import urllib.parse
import urllib.request

BINANCE_PRICE_URL = "https://api.binance.com/api/v3/ticker/price?symbol={}"
TELEGRAM_URL = "https://api.telegram.org/bot{}/sendMessage"
POLL_SECONDS = 30


def get_price(symbol: str) -> float:
    with urllib.request.urlopen(BINANCE_PRICE_URL.format(symbol), timeout=10) as resp:
        return float(json.load(resp)["price"])


def send_telegram(token: str, chat_id: str, text: str) -> None:
    data = urllib.parse.urlencode({"chat_id": chat_id, "text": text}).encode()
    with urllib.request.urlopen(TELEGRAM_URL.format(token), data=data, timeout=10) as resp:
        resp.read()


def parse_alerts(args: list[str]) -> list[tuple[str, str, float]]:
    if len(args) % 3 != 0 or not args:
        raise SystemExit("usage: price_alert.py SYMBOL above|below PRICE [SYMBOL above|below PRICE ...]")
    alerts = []
    for i in range(0, len(args), 3):
        symbol, direction, target = args[i].upper(), args[i + 1].lower(), float(args[i + 2])
        if direction not in ("above", "below"):
            raise SystemExit(f"direction must be 'above' or 'below', got {direction!r}")
        alerts.append((symbol, direction, target))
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
        for symbol, direction, target in pending:
            try:
                price = get_price(symbol)
            except Exception as exc:  # network or API error: keep the alert and retry
                print(f"{symbol}: price fetch failed ({exc})")
                remaining.append((symbol, direction, target))
                continue
            hit = price > target if direction == "above" else price < target
            if hit:
                msg = f"{symbol} is {direction} {target:g}: now {price:g}"
                send_telegram(token, chat_id, msg)
                print("sent:", msg)
            else:
                remaining.append((symbol, direction, target))
        pending = remaining
        if pending:
            time.sleep(POLL_SECONDS)


if __name__ == "__main__":
    main()

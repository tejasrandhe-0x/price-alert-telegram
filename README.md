# price-alert-telegram

Sends a Telegram DM when a price goes above or below a target. Works for crypto, stocks, ETFs, indices and FX. Standard library only, no installs and no API keys.

## Sources

| Provider | What it covers | Example |
|----------|----------------|---------|
| `binance` | Crypto pairs on Binance spot | `BTCUSDT` |
| `yahoo` | Stocks, ETFs, indices, FX and crypto from Yahoo Finance. Other exchanges use suffixes. | `AAPL`, `RELIANCE.NS` (India), `VOD.L` (London), `7203.T` (Tokyo), `EURUSD=X` |

Without a prefix, a Binance-style pair uses Binance and anything else uses Yahoo. To force a source, write `provider:symbol`, such as `yahoo:BTC-USD`.

Coverage depends on what these two providers serve. Some listed products won't have a price here.

## Setup

1. Create a bot with @BotFather and copy its token.
2. Send any message to your new bot, then open `https://api.telegram.org/bot<TOKEN>/getUpdates` to find your `chat.id`.
3. Export the variables:

       export TELEGRAM_BOT_TOKEN="..."
       export TELEGRAM_CHAT_ID="..."

## Usage

    python3 price_alert.py BTCUSDT above 100000 AAPL below 150 yahoo:RELIANCE.NS above 3000

Each alert fires once, then is removed. The script checks every 30 seconds and keeps running until all alerts have fired.

## Notes

- Yahoo Finance is an unofficial public endpoint. It can rate-limit or change without notice, and its terms of use apply.
- Prices are the last available quote from each source, not a guaranteed execution price.

## Status

Untested. Only checked that it compiles and that symbol parsing gives the expected provider.

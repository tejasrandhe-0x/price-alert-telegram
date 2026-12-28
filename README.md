# price-alert-telegram

Sends a Telegram DM when a crypto price goes above or below a target. Uses Binance public prices and the Telegram Bot API. Standard library only, no installs.

## Setup

1. Create a bot with @BotFather and copy its token.
2. Send any message to your new bot, then open `https://api.telegram.org/bot<TOKEN>/getUpdates` to find your `chat.id`.
3. Export the variables:

       export TELEGRAM_BOT_TOKEN="..."
       export TELEGRAM_CHAT_ID="..."

## Usage

    python3 price_alert.py BTCUSDT above 100000 ETHUSDT below 3000

Each alert fires once, then is removed. The script checks every 30 seconds and keeps running until all alerts have fired.

## Status

Untested. Only checked that it compiles.

#!/usr/bin/env python3
"""Nutrition Logger Telegram Bot."""

from __future__ import annotations

import logging

from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command

from nutrition_bot.handlers.commands import cmd_help, cmd_start
from nutrition_bot.handlers.messages import handle_message
from nutrition_bot.services.nanobot_client import NanobotClient
from nutrition_bot.settings import settings

log = logging.getLogger(__name__)


def main() -> None:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    )

    nanobot_client = NanobotClient(
        ws_url=settings.nanobot_ws_url,
        access_key=settings.nanobot_access_key,
    )

    dp = Dispatcher()

    # Register command handlers
    dp.message.register(cmd_start, Command("start"))
    dp.message.register(cmd_help, Command("help"))

    # Register message handler for all other text messages (including /advice, /history)
    async def handle_with_client(message: types.Message, bot: Bot):
        await handle_message(message, nanobot_client, bot=bot)

    dp.message.register(handle_with_client)

    log.info("nutrition_bot_starting")
    dp.run_polling(Bot(token=settings.bot_token))


if __name__ == "__main__":
    main()

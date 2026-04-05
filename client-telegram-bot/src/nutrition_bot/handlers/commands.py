"""Command handlers for /start and /help."""

from aiogram import types


async def cmd_start(message: types.Message):
    """Handle /start command."""
    await message.answer(
        "👋 Hi! I'm your Nutrition Logger bot.\n\n"
        "Log meals and get AI-powered nutrition tips.\n\n"
        "To log a meal, just type what you ate:\n"
        "  chicken rice with vegetables\n"
        "Or use the command:\n"
        "  /meal chicken rice\n\n"
        "Commands:\n"
        "/advice — Get personalized nutrition tips\n"
        "/history — See your recent meals\n"
        "/restart — Clear all data and start fresh\n"
        "/help — Show this message\n\n"
        "You can also ask nutrition questions:\n"
        "  How much protein do I need?\n"
        "  Is sugar bad for me?"
    )


async def cmd_help(message: types.Message):
    """Handle /help command."""
    await message.answer(
        "How to use this bot:\n\n"
        "Log a meal (two ways):\n"
        "  Just type what you ate:\n"
        "  I had chicken and rice for lunch\n"
        "  Or use the command:\n"
        "  /meal chicken rice\n\n"
        "Get tips:\n"
        "  /advice — Personalized nutrition tips\n"
        "  /history — View your recent meals\n\n"
        "Ask questions:\n"
        "  Just type your question:\n"
        "  How much sugar is too much?\n"
        "  What foods are high in protein?\n\n"
        "Other:\n"
        "  /restart — Clear all data and start fresh\n"
        "  /start — Welcome message"
    )

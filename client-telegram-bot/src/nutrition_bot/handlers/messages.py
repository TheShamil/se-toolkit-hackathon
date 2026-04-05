"""Message handler — forwards user messages to the nanobot agent."""

import logging
import re

from aiogram import types

from nutrition_bot.services.nanobot_client import NanobotClient

log = logging.getLogger(__name__)

# Map commands to prompts that the agent understands
COMMAND_PROMPTS = {
    "/advice": "Give me exactly 2 short nutrition tips based on my meal history. Just bullet points, no headers, no sections, no separators, no questions at the end. Maximum 60 words.",
    "/history": "List my recent meals as a simple bullet list. Format each as: • date/time (UTC) — food. No tables, no headers, no extra text. Maximum 50 words.",
}

# Commands handled locally (not forwarded to nanobot)
LOCAL_COMMANDS = {"/restart"}

# Meal logging command prefix
MEAL_PREFIX = "/meal "

# Loading messages shown while waiting for the agent
LOADING_MESSAGES = {
    "/advice": "🤔 Analyzing your meal history…",
    "/history": "📋 Fetching your recent meals…",
}
DEFAULT_LOADING = "⏳ Thinking…"


def _get_loading_message(text: str) -> str:
    """Get the appropriate loading message for the input."""
    lower = text.lower()
    if lower in LOADING_MESSAGES:
        return LOADING_MESSAGES[lower]
    if lower.startswith(MEAL_PREFIX.lower()):
        return "🍽️ Logging your meal…"
    return DEFAULT_LOADING


def _clean_markdown_for_telegram(text: str, is_command: str | None = None) -> str:
    """Clean up LLM output for Telegram display."""
    # Remove markdown table rows
    lines = text.split("\n")
    result = []
    for line in lines:
        stripped = line.strip()
        # Skip markdown table separator rows
        if re.match(r"^\|[\s\-:|]+\|$", stripped):
            continue
        # Convert table rows to bullet points
        if stripped.startswith("|") and stripped.endswith("|"):
            cells = [c.strip() for c in stripped.split("|") if c.strip()]
            if cells:
                result.append("• " + " — ".join(cells))
        else:
            result.append(line)
    text = "\n".join(result)

    # Remove markdown headers (#, ##, ###)
    text = re.sub(r"^#{1,6}\s*", "", text, flags=re.MULTILINE)

    # Remove horizontal rules
    text = re.sub(r"\n---+\n", "\n", text)

    # Remove bold markers
    text = text.replace("**", "")

    # For /advice: remove any meal history listing (lines that look like meal entries)
    if is_command == "/advice":
        lines = text.split("\n")
        filtered = []
        for line in lines:
            stripped = line.strip()
            # Skip lines that look like meal listings (contain time patterns or "meal")
            if re.search(r"\d{1,2}:\d{2}", stripped) and any(
                kw in stripped.lower() for kw in ["meal", "chicken", "rice", "cabbage", "apple", "lunch", "dinner", "breakfast"]
            ):
                continue
            # Skip section headers about patterns/history
            if any(kw in stripped.lower() for kw in ["patterns i notice", "your meal history", "your recent meals", "meal history analysis"]):
                continue
            # Skip "would you like" / "do you have" follow-up questions
            if re.match(r"^(would|do|could|should|let me|feel free)", stripped, re.IGNORECASE):
                continue
            if stripped:
                filtered.append(stripped)
        text = "\n".join(filtered)

    # Collapse multiple blank lines
    text = re.sub(r"\n{3,}", "\n\n", text).strip()

    return text


async def handle_message(
    message: types.Message,
    nanobot_client: NanobotClient,
    bot: types.Bot | None = None,
):
    """Handle incoming text messages by forwarding to nanobot."""
    if not message.text:
        return

    text = message.text.strip()
    user_id = str(message.from_user.id) if message.from_user else "unknown"
    command = text.lower() if text.lower() in COMMAND_PROMPTS else None

    # Handle /restart locally — clear data and show start menu
    if text.lower() in LOCAL_COMMANDS:
        await _handle_restart(message, user_id)
        return

    # Handle /meal <description> — log a meal
    if text.lower().startswith(MEAL_PREFIX.lower()):
        description = text[len(MEAL_PREFIX):].strip()
        if not description:
            await message.answer("Usage: /meal <what you ate>, e.g. /meal chicken rice")
            return
        prompt = f"Log this meal for the user: {description}. Reply in 1 short sentence confirming it's logged."
    # Free text — treat as a general question
    elif command is None:
        prompt = f"Answer in 2-3 short sentences maximum. No headers, no sections, no bullet lists unless essential. {text}"
    # Known command (/advice, /history)
    else:
        prompt = COMMAND_PROMPTS[text.lower()]

    # Prepend user context so the agent knows who is talking
    enriched = f"[user_id: {user_id}] {prompt}"

    log.info(
        "forwarding_to_nanobot",
        extra={"user_id": user_id, "command": command is not None},
    )

    # Show typing indicator and loading message
    if bot:
        await bot.send_chat_action(chat_id=message.chat.id, action="typing")
    loading_text = _get_loading_message(text)
    loading_msg = await message.answer(loading_text)

    try:
        response = await nanobot_client.ask(enriched)
        content = response.get("content", "")
        if not content:
            content = "I'm sorry, I couldn't process that. Please try again."

        # Clean up formatting for Telegram
        content = _clean_markdown_for_telegram(content, is_command=command)

        # Edit the loading message with the actual response
        await loading_msg.edit_text(content, parse_mode="Markdown")
    except Exception as exc:
        log.exception("nanobot_request_failed")
        await loading_msg.edit_text(f"⚠️ Sorry, something went wrong: {exc}")


async def _handle_restart(message: types.Message, user_id: str) -> None:
    """Clear all meal data for the user and show the start menu."""
    import aiohttp

    backend_url = "http://se-toolkit-hackathon-backend-1:8000"
    try:
        async with aiohttp.ClientSession() as session:
            async with session.delete(f"{backend_url}/meals/{user_id}", timeout=aiohttp.ClientTimeout(total=10)) as resp:
                resp.raise_for_status()
    except Exception as exc:
        log.warning("restart_backend_failed", extra={"error": str(exc)})
        # Still show start menu even if backend call fails

    await message.answer(
        "🔄 Data cleared! Starting fresh.\n\n"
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

# AI Nutrition Logger — Telegram Bot

An intelligent Telegram bot that logs your meals and gives personalized nutrition advice powered by AI.

## Demo

Meal logging:

![Meal logging](screenshots/meal_logging.png)

History of meals:

![History of meals](screenshots/history.png)

AI advice:

![AI advice](screenshots/advice.png)

General question:

![General question](screenshots/general_question.png)

## Product Context

**End users:** Health-conscious people who want effortless food logging and meaningful feedback on their eating habits.

**Problem:** Keeping a food diary manually is tedious. Traditional calorie counters require complex input and don't give quality feedback. People who care about their health don't want to spend time on manual calorie and macro tracking in bulky apps.

**Solution:** A Telegram bot where you simply type what you ate — the bot saves it to a database and, on demand, analyzes your eating history with AI to give concrete, actionable advice on how to improve your diet.

## Features

### Implemented
- **Meal logging** — type what you ate in free text or use `/meal <description>`
- **Meal history** — `/history` shows your recent meals as a simple list
- **AI nutrition advice** — `/advice` gives 2 short personalized tips based on your eating patterns
- **General nutrition questions** — ask anything like "How much sugar is too much?" and get a short answer
- **Restart** — `/restart` clears all your data and starts fresh
- **Persistent storage** — all meals stored in PostgreSQL
- **Dockerized** — all services run in containers

### Not yet implemented
- Photo-based meal recognition
- Daily meal reminders
- Calorie and macro breakdown per meal
- Weekly nutrition reports

## Usage

Open the bot in Telegram and use it like this:

**Log a meal** (two ways):
- Just type what you ate: `chicken rice with vegetables`
- Or use the command: `/meal chicken rice`

**Get tips:**
- `/advice` — get 2 short personalized nutrition tips
- `/history` — view your recent meals

**Ask questions:**
- Just type your question: `How much protein do I need?`

**Other:**
- `/restart` — clear all data and start fresh
- `/start` — welcome message
- `/help` — usage instructions

## Architecture

```
[Telegram Bot] ───WebSocket─── [Nanobot Agent] ─── [LLM API]
                                      │
                                [MCP Tools]
                                      │
                           [FastAPI Backend] ─── [PostgreSQL]
```

| Service | Description |
|---|---|
| `backend` | FastAPI service. Stores meal logs via REST API. |
| `postgres` | PostgreSQL database for persistent meal storage. |
| `nanobot` | AI agent gateway with MCP tools. Connects to the LLM. |
| `client-telegram-bot` | Telegram bot that forwards messages to the agent via WebSocket. |

## Deployment

### Target OS

Ubuntu 24.04 (VM or bare metal).

### Prerequisites

- Docker and Docker Compose v2
- A Telegram bot token from [@BotFather](https://t.me/BotFather)
- Access to an OpenAI-compatible LLM API (e.g. OpenAI, Qwen, or local Ollama)

### Step-by-step

1. Clone the repository:
   ```bash
   git clone <your-repo-url> se-toolkit-hackathon
   cd se-toolkit-hackathon
   ```

2. Copy the environment file and fill in your values:
   ```bash
   cp .env.example .env
   ```
   Edit `.env` and set at minimum:
   - `BOT_TOKEN` — your Telegram bot token
   - `LLM_API_KEY` — your LLM API key
   - `LLM_API_BASE_URL` — your LLM API endpoint (e.g. `https://api.openai.com/v1`)
   - `LLM_API_MODEL` — model name (e.g. `gpt-4o-mini`)
   - `NANOBOT_ACCESS_KEY` — any password you choose

   > **Note:** You need access to an OpenAI-compatible LLM API. Set `LLM_API_BASE_URL` and `LLM_API_KEY` in `.env` before starting.

3. Start all services:
   ```bash
   docker compose up --build -d
   ```

4. Wait ~30 seconds for PostgreSQL to initialize, then open Telegram and message your bot.

### Troubleshooting

- **Bot doesn't respond:** Check logs with `docker compose logs --tail=20 client-telegram-bot nanobot`
- **LLM errors:** Verify your LLM API is reachable from the VM. If using the Qwen Code API from Lab 8, make sure the nanobot container is on the same Docker network.
- **Telegram blocked on VM:** The Telegram Bot API may be blocked on university VMs. Run the bot container locally or on a non-blocked server and point `NANOBOT_WS_URL` to your deployed nanobot instance.

## License

MIT

# Telegram Expense Tracker Bot

## Recent Changes

**2025-10-19: Полная реализация бота**
- ✅ Установлены все зависимости (aiogram 3.22, FastAPI 0.115, Supabase 2.22, OpenAI 1.54, websockets 15.0)
- ✅ Создана структура проекта: app/main.py, app/bot.py, app/keyboards.py, app/storage/, app/analytics.py, app/advice.py
- ✅ Реализован FSM-мастер добавления расходов с Inline-клавиатурами (сумма, категория, заметка, дата, подтверждение)
- ✅ Настроен webhook через FastAPI с lifespan context manager
- ✅ Реализована аналитика (сегодня, месяц, топ категории)
- ✅ Реализован AI-модуль с опциональными GPT-рекомендациями (USE_GPT=false по умолчанию)
- ✅ Экспорт в CSV
- ✅ Сервер успешно запущен и работает на порту 5000
- ✅ Webhook установлен: https://telegram-track-codingreplit160.replit.app/telegram/webhook
- ✅ Создана документация: README.md и SETUP_GUIDE.md
- ✅ Обновлен requirements.txt с финальными версиями пакетов

**Статус:** Бот полностью функционален и готов к использованию. Требуется только создать таблицу в Supabase.

## Overview

A button-based Telegram bot for tracking personal expenses, built with Python. Users interact entirely through buttons and inline keyboards to record expenses, view analytics, and optionally receive AI-powered financial advice. The bot uses a webhook architecture for real-time message processing and stores all data in Supabase.

**Key Features:**
- Fully button-driven interface (no text commands required)
- Expense tracking with categories, notes, and dates
- Daily and monthly analytics with top spending categories
- CSV export functionality
- Optional GPT-4o-mini powered financial advice (disabled by default to save costs)
- Optimized for UZS (Uzbek Som) currency
- Built-in calculator for amount input
- Timezone-aware date handling (Asia/Tashkent)

## User Preferences

Preferred communication style: Simple, everyday language.

## System Architecture

### Backend Framework
**Technology:** FastAPI with uvicorn ASGI server

**Rationale:** FastAPI provides async support needed for webhook handling and integrates seamlessly with aiogram v3. The webhook pattern (vs. polling) enables faster response times and better scalability on Replit's hosting environment.

**Key Components:**
- Lifespan context manager for webhook setup/teardown
- `/healthz` endpoint for health checks
- `/telegram/webhook` POST endpoint for receiving updates from Telegram

### Bot Framework
**Technology:** aiogram v3.x

**Rationale:** Modern async Telegram bot framework with clean separation of handlers, strong typing support via Pydantic, and built-in FSM (Finite State Machine) capabilities for multi-step interactions.

**Architectural Patterns:**
- Dispatcher pattern for routing updates to handlers
- State machine for multi-step flows (amount input → category selection → note → confirmation)
- Inline keyboard builders for dynamic button generation
- Reply keyboards for persistent main menu

### Data Storage Layer
**Technology:** Supabase (PostgreSQL)

**Design Pattern:** Repository pattern with abstract base class

**Schema:**
```sql
expenses table:
- id: uuid (primary key)
- user_id: bigint
- amount: numeric (validated: 0 < amount < 1e9)
- currency: text
- category: text
- note: text (optional)
- tx_date: date
- created_at: timestamptz
```

**Indexes:**
- Composite index on (user_id, tx_date) for daily/monthly queries
- Descending index on created_at for "last expense" retrieval

**Rationale:** 
- Abstract `ExpenseStore` base class allows future database swaps without changing business logic
- Supabase provides managed PostgreSQL with REST API
- Async client operations prevent blocking the event loop
- Proper validation constraints at database level

### User Interface Architecture
**Pattern:** Button-driven, stateful conversations

**Main Menu Structure:**
- ➕ Add Expense → Multi-step flow
- 📅 Today / 🗓 Month → Analytics views
- ↩️ Undo Last → Quick expense deletion
- 📤 Export → CSV generation
- 💡 Advice → Optional GPT recommendations

**Amount Input Flow:**
1. Quick buttons (1K, 5K, 10K, 20K, 50K, 100K UZS)
2. Calculator mode with custom keypad (0-9, ⌫, 000, ✓)
3. State management tracks current input and transitions

**Category Selection:**
Predefined categories: 🍲 Food, 🚕 Transport, 🧾 Utilities, 🛍 Shopping, 💊 Health, 🗂 Other

### Timezone Handling
**Technology:** python-dateutil

**Strategy:** All date operations use configured timezone (default: Asia/Tashkent) via `TZ` environment variable. Helper functions (`get_today()`, `get_yesterday()`) ensure consistent date boundaries across user interactions and database queries.

### Analytics Module
**Components:**
- `get_today_summary()`: Sum of expenses for current day
- `get_month_summary()`: Monthly total + top 3 categories
- Top categories query: GROUP BY category with SUM aggregation, ordered by total descending

**Export Format:** CSV with columns: date, category, amount, currency, note

### AI Advice System (Optional)
**Default Mode:** Static tips (no API calls)

**GPT Mode (when `USE_GPT=true`):**
- Model: gpt-4o-mini (cost-optimized)
- Hard limits: max 1200 input tokens, 250 output tokens, 15s timeout
- Triggers: User explicitly requests via 💡 Advice button
- Input: Last 30 days total + top 3 categories
- Output: 3-5 actionable bullet points

**Rationale:** 
- Disabled by default to minimize API costs
- Tight token limits prevent runaway usage
- Fallback to static tips if API unavailable
- Single synchronous call (no background/repeated requests)

**Error Handling:** Graceful degradation to static tips if OpenAI API fails or times out

### Environment Configuration
**Required Variables:**
- `TELEGRAM_BOT_TOKEN`: Bot authentication
- `SUPABASE_URL`, `SUPABASE_ANON_KEY`: Database connection
- `PUBLIC_URL`: Webhook endpoint (e.g., https://project.replit.dev)

**Optional Variables:**
- `TZ`: Timezone (default: Asia/Tashkent)
- `USE_GPT`: Enable AI advice (default: false)
- `OPENAI_API_KEY`: Required only if USE_GPT=true
- `GPT_MODEL`, `GPT_MAX_INPUT_TOKENS`, `GPT_MAX_OUTPUT_TOKENS`, `GPT_TIMEOUT_SECONDS`: AI tuning parameters

## External Dependencies

### Third-Party Services

**Telegram Bot API**
- Purpose: Message delivery and user interaction
- Integration: Webhook-based (POST to `/telegram/webhook`)
- Setup: Token from @BotFather, webhook registered via `bot.set_webhook()`

**Supabase**
- Purpose: PostgreSQL database hosting and management
- Integration: REST API client via `supabase-py` library
- Authentication: Anonymous key for public operations
- Operations: Insert, select with filters, aggregations (SUM, GROUP BY), ordering

**OpenAI API (Optional)**
- Purpose: GPT-4o-mini powered financial advice
- Integration: Official `openai` Python SDK
- Trigger: Manual user request (💡 Advice button)
- Cost Controls: Token limits, timeout, disabled by default

### Python Libraries

**Core Framework:**
- `aiogram==3.22.0`: Telegram bot framework with async support
- `fastapi==0.115.5`: Web framework for webhook server
- `uvicorn==0.30.6`: ASGI server

**Data & Database:**
- `supabase==2.22.0`: Supabase client library
- `pydantic==2.11.10`: Data validation and serialization
- `python-dateutil==2.9.0`: Timezone-aware date handling

**AI (Conditional):**
- `openai==1.54.3`: ChatGPT API client (only installed if USE_GPT=true)

**Communication:**
- `websockets==15.0.1`: WebSocket support for aiogram

### Deployment Platform
**Replit:** Hosting environment providing:
- HTTPS endpoint for webhook
- Environment secrets management
- Always-on deployment capability
- Automatic `PUBLIC_URL` assignment
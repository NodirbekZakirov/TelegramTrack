# 📊 Telegram Expense Tracker Bot

Кнопочный Telegram-бот для отслеживания расходов на Python с aiogram v3, FastAPI webhook, Supabase и опциональными GPT-рекомендациями.

## ✨ Возможности

- 🤖 **Кнопочный интерфейс** - полностью управляется через кнопки
- 💾 **Supabase** - надёжное хранение данных
- 📱 **Webhook** - быстрая реакция на сообщения через FastAPI
- 🧮 **Калькулятор** - удобный ввод сумм
- 📊 **Аналитика** - статистика по дням и месяцам
- 💡 **AI-советы** - опциональные рекомендации от GPT-4o-mini
- 📤 **Экспорт** - выгрузка данных в CSV
- 💰 **UZS валюта** - оптимизировано для узбекских сумов

## 🚀 Быстрый старт

### 1. Создайте таблицу в Supabase

Откройте SQL Editor в вашем Supabase проекте и выполните:

```sql
create extension if not exists "uuid-ossp";

create table if not exists public.expenses (
  id uuid primary key default uuid_generate_v4(),
  user_id bigint not null,
  amount numeric not null check (amount > 0 and amount < 1e9),
  currency text not null,
  category text not null,
  note text,
  tx_date date not null,
  created_at timestamptz not null default now()
);

create index if not exists idx_expenses_user_date on public.expenses (user_id, tx_date);
create index if not exists idx_expenses_created_at on public.expenses (created_at desc);
```

### 2. Настройте Secrets в Replit

Добавьте следующие переменные окружения в Replit Secrets:

**Обязательные:**
- `TELEGRAM_BOT_TOKEN` - токен от [@BotFather](https://t.me/BotFather)
- `SUPABASE_URL` - URL вашего Supabase проекта
- `SUPABASE_ANON_KEY` - публичный ключ Supabase
- `PUBLIC_URL` - URL вашего Replit приложения (например, `https://ваш-проект.replit.dev`)

**Опциональные (для AI-советов):**
- `USE_GPT` - `true` для включения AI (по умолчанию `false`)
- `OPENAI_API_KEY` - ключ OpenAI API (если `USE_GPT=true`)
- `GPT_MODEL` - модель GPT (по умолчанию `gpt-4o-mini`)
- `GPT_MAX_INPUT_TOKENS` - макс. токенов входа (по умолчанию `1200`)
- `GPT_MAX_OUTPUT_TOKENS` - макс. токенов выхода (по умолчанию `250`)
- `GPT_TIMEOUT_SECONDS` - таймаут запроса (по умолчанию `15`)

**Дополнительные:**
- `TZ` - временная зона (по умолчанию `Asia/Tashkent`)

### 3. Запустите бота

Нажмите **Run** в Replit. Сервер автоматически установит webhook.

### 4. Проверьте работу

#### Проверка healthcheck:
```bash
curl https://ваш-проект.replit.dev/healthz
```
Должно вернуться: `"ok"`

#### Проверка webhook (опционально):
```bash
curl "https://api.telegram.org/bot<ВАШ_ТОКЕН>/getWebhookInfo"
```

#### Тестирование в Telegram:
1. Найдите вашего бота в Telegram
2. Отправьте `/start`
3. Используйте кнопки главного меню

## 📖 Использование

### Главное меню

- **➕ Добавить расход** - создать новую запись (FSM-мастер с шагами)
- **📅 Сегодня** - сумма расходов за сегодня
- **🗓 Месяц** - сумма и топ-3 категории за текущий месяц  
- **↩️ Отменить последнюю** - удалить последнюю запись
- **📤 Экспорт** - выгрузить расходы за месяц в CSV
- **💡 Советы** - получить рекомендации (AI или локальные)

### Добавление расхода

Пошаговый мастер с Inline-кнопками:

1. **Сумма** - быстрые кнопки (1K-100K) или калькулятор
2. **Валюта** - UZS (сум)
3. **Категория** - 6 вариантов:
   - 🍲 Еда
   - 🚕 Транспорт
   - 🧾 Коммуналка
   - 🛍 Покупки
   - 💊 Здоровье
   - 🗂 Другое
4. **Заметка** - опционально
5. **Дата** - сегодня/вчера/другая
6. **Подтверждение** - проверка и сохранение

### AI-советы (опционально)

При `USE_GPT=false` (по умолчанию):
- Локальные советы-шаблоны
- Бесплатно, без расхода токенов

При `USE_GPT=true`:
- Персонализированные рекомендации от GPT-4o-mini
- Анализ последних 30 дней
- Жёсткие лимиты: 1200 токенов вход / 250 токенов выход
- Таймаут 15 секунд
- **ОДИН** вызов GPT только по команде `/advice` или кнопке "💡 Советы"

## 🏗️ Архитектура

```
/app
  main.py                 # FastAPI + webhook + startup
  bot.py                  # aiogram Dispatcher/Router, FSM, хэндлеры
  keyboards.py            # Reply/Inline клавиатуры
  storage/
    __init__.py
    base.py               # интерфейс хранилища
    supabase_store.py     # реализация на Supabase
  analytics.py            # метрики: суммы/категории/месяц
  advice.py               # AI-рекомендации (GPT) c лимитами
  schemas.py              # Pydantic модели
  utils.py                # форматирование, валидации
```

## 🔧 Технологии

- **Python 3.11**
- **aiogram 3.22** - асинхронный Telegram Bot API фреймворк
- **FastAPI 0.115** - современный веб-фреймворк
- **Supabase 2.22** - PostgreSQL база данных
- **OpenAI 1.54** - опциональная интеграция с GPT-4o-mini
- **Pydantic 2.11** - валидация данных
- **python-dateutil 2.9** - работа с датами

## 💾 База данных

Все расходы хранятся в Supabase PostgreSQL:

- `id` - UUID (primary key)
- `user_id` - ID пользователя Telegram
- `amount` - сумма (0 < amount < 1млрд)
- `currency` - валюта (UZS)
- `category` - категория
- `note` - заметка (опционально)
- `tx_date` - дата расхода
- `created_at` - время создания записи

## 🔒 Безопасность

- Все секреты хранятся в Replit Secrets (переменные окружения)
- Никогда не логируются API ключи
- Webhook HTTPS-only
- Валидация данных через Pydantic

## 📊 Экономия кредитов

По умолчанию бот работает **БЕЗ AI**:
- ❌ Нет GPT вызовов
- ❌ Нет Whisper (голосовой ввод не используется)
- ❌ Нет фоновых/повторных LLM-запросов
- ✅ Все функции доступны без AI

При `USE_GPT=true`:
- Только **ОДИН** вызов GPT по команде `/advice`
- Жёсткие лимиты токенов
- Короткий таймаут 15 сек
- Никаких автоматических вызовов

## 🛠️ Разработка

### Установка зависимостей

```bash
pip install -r requirements.txt
```

### Локальный запуск

```bash
python -m uvicorn app.main:app --host 0.0.0.0 --port 5000
```

### Команды бота

- `/start` - приветствие + главное меню
- `/help` - справка
- `/advice` - получить советы

## 📝 Примеры

### Добавление расхода

1. Нажмите "➕ Добавить расход"
2. Выберите сумму или используйте калькулятор
3. Подтвердите UZS
4. Выберите категорию (например, "🍲 Еда")
5. Пропустите заметку или добавьте
6. Выберите "Сегодня"
7. Проверьте и нажмите "✅ Сохранить"

Результат: `✅ Расход сохранён! 10 000 UZS · 🍲 Еда (Сегодня: 55 000 UZS)`

### Просмотр статистики

**Сегодня:**
```
📅 Сегодня потрачено: 55 000 UZS
```

**Месяц:**
```
🗓 Месяц (2025-10): 450 000 UZS

📊 Топ категории:
1. 🍲 Еда: 180 000 UZS
2. 🚕 Транспорт: 120 000 UZS
3. 🛍 Покупки: 80 000 UZS
```

### AI-советы (если USE_GPT=true)

```
💰 Итого за 30 дней: 450 000 UZS

📊 Топ категории:
  • 🍲 Еда: 180 000 UZS
  • 🚕 Транспорт: 120 000 UZS
  • 🛍 Покупки: 80 000 UZS

🤖 AI Советы:
- Set monthly limit for Food category: 160,000 UZS (-10%)
- Implement 24-hour rule for impulse purchases >50K UZS
- Auto-transfer 10% to savings at month start
- Use cashback for Transport expenses
- Track small daily expenses (<5K) - they add up
```

## 🐛 Отладка

### Проверка логов

Логи доступны в консоли Replit или через:

```bash
curl https://ваш-проект.replit.dev/healthz
```

### Проверка webhook

```bash
curl "https://api.telegram.org/bot<TOKEN>/getWebhookInfo"
```

Должно показать:
- `url`: ваш PUBLIC_URL/telegram/webhook
- `has_custom_certificate`: false
- `pending_update_count`: 0

## 📄 Лицензия

MIT

## 👨‍💻 Автор

Создано для Replit AI

## 🤝 Поддержка

Если возникли вопросы:
1. Проверьте, что все Secrets установлены
2. Проверьте, что таблица в Supabase создана
3. Проверьте логи в консоли Replit
4. Убедитесь, что webhook установлен корректно

# app/main.py — вставь полностью
import os
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from aiogram import types
from app.bot import bot, dp

@asynccontextmanager
async def lifespan(app: FastAPI):
    public_url = os.getenv("PUBLIC_URL")
    if public_url:
        webhook_url = f"{public_url}/telegram/webhook"
        await bot.set_webhook(webhook_url)
        print(f"✅ Webhook set to: {webhook_url}")
    else:
        print("⚠️ PUBLIC_URL not set, webhook not configured")

    # Диагностика: покажем зарегистрированные маршруты
    for r in app.router.routes:
        print("ROUTE:", getattr(r, "path", "?"), sorted(getattr(r, "methods", []) or []))

    yield
    await bot.session.close()

app = FastAPI(lifespan=lifespan)

@app.get("/")
async def root():
    return {"status": "up", "health": "/healthz", "webhook": "/telegram/webhook"}

@app.get("/healthz")
async def healthz():
    return "ok"

# Тестовый POST, чтобы руками проверить 200 ОК
@app.post("/telegram/webhook-test")
async def webhook_test():
    return {"ok": True, "received": True}

# Основной вебхук (оба варианта со слэшем и без)
@app.post("/telegram/webhook")
@app.post("/telegram/webhook/")
async def telegram_webhook(request: Request):
    data = await request.json()
    print("UPDATE IN:", data)  # лог входящего апдейта
    update = types.Update.model_validate(data)
    await dp.feed_update(bot, update)
    return {"ok": True}

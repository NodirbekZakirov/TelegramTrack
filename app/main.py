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
    
    yield
    
    await bot.session.close()

app = FastAPI(lifespan=lifespan)

@app.get("/healthz")
async def healthz():
    return "ok"

@app.post("/telegram/webhook")
async def telegram_webhook(request: Request):
    data = await request.json()
    update = types.Update.model_validate(data)
    await dp.feed_update(bot, update)
    return {"ok": True}

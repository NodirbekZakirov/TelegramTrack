import os
from typing import List, Tuple
import asyncio
from app.utils import format_amount

USE_GPT = os.getenv("USE_GPT", "false").lower() == "true"

def _build_summary_text(total_uzs: float, top_cats: List[Tuple[str, float]]) -> str:
    lines = [f"Total 30d (UZS): {int(float(total_uzs))}"]
    for name, val in (top_cats or [])[:3]:
        lines.append(f"{name}: {int(float(val))}")
    return "\n".join(lines)

def _render_offline_advice(total_uzs: float, top_cats: List[Tuple[str, float]]) -> str:
    if not total_uzs:
        return (
            "💰 Итого за 30 дней: 0 UZS\n\n"
            "Пока нет трат за последние 30 дней.\n"
            "Советы:\n"
            "  • Запишите первую покупку через «➕ Добавить расход»\n"
            "  • Начните с 3–4 простых категорий\n"
            "  • Поставьте недельный лимит"
        )

    tips = [
        "Поставьте месячный лимит на топ-категорию (-10%)",
        "Сделайте 1 «день без трат» каждую неделю",
        "Автосписание 5–10% на сбережения в начале месяца",
    ]

    parts = [f"💰 Итого за 30 дней: {format_amount(float(total_uzs), 'UZS')}"]
    if top_cats:
        parts.append("\n📊 Топ категории:")
        for name, val in top_cats[:3]:
            parts.append(f"  • {name}: {format_amount(float(val), 'UZS')}")
    parts.append("\n💡 Советы:")
    parts += [f"  • {t}" for t in tips]
    out = "\n".join(parts)
    # страховка от лимита Telegram
    return out[:3800]

async def get_advice_text(total_uzs: float, top_cats: List[Tuple[str, float]]) -> str:
    # офлайн-ветка или нет ключа — быстрый фолбек
    if not USE_GPT or not os.getenv("OPENAI_API_KEY"):
        return _render_offline_advice(total_uzs, top_cats)

    # нормализуем вход
    total_uzs = float(total_uzs or 0)
    top_cats = [(str(n), float(v)) for n, v in (top_cats or [])]

    async def _call_openai() -> str:
        from openai import OpenAI
        client = OpenAI(api_key=os.environ["OPENAI_API_KEY"])
        sys = (
            "You are a concise personal finance assistant for Telegram. "
            "Return only a short bullet list (3–5 items), actionable, no fluff."
        )
        user = (
            "Here is my last-30-days expense summary in UZS with top categories:\n"
            + _build_summary_text(total_uzs, top_cats)
            + "\nConstraints: bullet list, <=250 tokens, no intro/outro."
        )
        rsp = client.chat.completions.create(
            model=os.getenv("GPT_MODEL", "gpt-4o-mini"),
            messages=[
                {"role": "system", "content": sys},
                {"role": "user", "content": user},
            ],
            max_tokens=int(os.getenv("GPT_MAX_OUTPUT_TOKENS", "250")),
            timeout=int(os.getenv("GPT_TIMEOUT_SECONDS", "15")),  # пер-запросный таймаут
        )
        return (rsp.choices[0].message.content or "").strip()

    try:
        # выносим синхронный вызов в отдельный поток, чтобы не блокировать loop
        ai_advice = await asyncio.to_thread(_call_openai)
        header = [f"💰 Итого за 30 дней: {format_amount(total_uzs, 'UZS')}"]
        if top_cats:
            header.append("\n📊 Топ категории:")
            for name, val in top_cats[:3]:
                header.append(f"  • {name}: {format_amount(val, 'UZS')}")
        header.append("\n🤖 AI Советы:\n" + ai_advice)
        out = "\n".join(header)
        return out[:3800]  # страховка от 4096
    except Exception as e:
        # тихо откатываемся на офлайн-советы (без падения команды)
        fallback = _render_offline_advice(total_uzs, top_cats)
        return f"{fallback}\n\n❗ AI недоступен: {e}"

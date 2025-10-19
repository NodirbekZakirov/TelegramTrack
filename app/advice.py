import os
from typing import List, Tuple
from app.utils import format_amount

USE_GPT = os.getenv("USE_GPT", "false").lower() == "true"

def build_summary_text(total_uzs: float, top_cats: List[Tuple[str, float]]) -> str:
    lines = [f"Total 30d (UZS): {int(total_uzs)}"]
    for name, val in top_cats[:3]:
        lines.append(f"{name}: {int(val)}")
    return "\n".join(lines)

async def get_advice_text(total_uzs: float, top_cats: List[Tuple[str, float]]) -> str:
    if not USE_GPT or not os.getenv("OPENAI_API_KEY"):
        tips = [
            "Поставьте месячный лимит на топ-категорию (-10%)",
            "Выделите 'день без трат' 1 раз в неделю",
            "Автосписание 5–10% на сбережения в начале месяца"
        ]
        
        summary_lines = [f"💰 Итого за 30 дней: {format_amount(total_uzs, 'UZS')}"]
        if top_cats:
            summary_lines.append("\n📊 Топ категории:")
            for name, val in top_cats[:3]:
                summary_lines.append(f"  • {name}: {format_amount(val, 'UZS')}")
        
        summary_lines.append("\n💡 Советы:")
        for tip in tips:
            summary_lines.append(f"  • {tip}")
        
        return "\n".join(summary_lines)

    try:
        from openai import OpenAI
        
        client = OpenAI(
            api_key=os.environ["OPENAI_API_KEY"],
            timeout=int(os.getenv("GPT_TIMEOUT_SECONDS", "15"))
        )
        
        sys = ("You are a personal finance assistant. Be concise. "
               "Return 3-5 actionable, concrete tips based on the data.")
        user = ("Here is my last-30-days expense summary in UZS with top categories.\n"
                + build_summary_text(total_uzs, top_cats) +
                "\nConstraints: bullet list, <=250 tokens, no fluff.")
        
        rsp = client.chat.completions.create(
            model=os.getenv("GPT_MODEL", "gpt-4o-mini"),
            messages=[
                {"role": "system", "content": sys},
                {"role": "user", "content": user}
            ],
            max_tokens=int(os.getenv("GPT_MAX_OUTPUT_TOKENS", "250"))
        )
        
        ai_advice = (rsp.choices[0].message.content or "").strip()
        
        summary_lines = [f"💰 Итого за 30 дней: {format_amount(total_uzs, 'UZS')}"]
        if top_cats:
            summary_lines.append("\n📊 Топ категории:")
            for name, val in top_cats[:3]:
                summary_lines.append(f"  • {name}: {format_amount(val, 'UZS')}")
        
        summary_lines.append(f"\n🤖 AI Советы:\n{ai_advice}")
        
        return "\n".join(summary_lines)
        
    except Exception as e:
        return f"❌ Ошибка при получении AI-советов: {str(e)}\n\nПопробуйте позже или проверьте настройки."

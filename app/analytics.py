from app.storage.base import ExpenseStore
from app.utils import format_amount

async def get_today_summary(store: ExpenseStore, user_id: int, today) -> str:
    total = await store.sum_today(user_id, today)
    return f"📅 Сегодня потрачено: {format_amount(float(total), 'UZS')}"

async def get_month_summary(store: ExpenseStore, user_id: int, year: int, month: int) -> str:
    total = await store.sum_month(user_id, year, month)
    top_cats = await store.top_categories_month(user_id, year, month, limit=3)

    if not total and not top_cats:
        return f"🗓 Месяц ({year}-{month:02d}): нет расходов"

    lines = [f"🗓 Месяц ({year}-{month:02d}): {format_amount(float(total), 'UZS')}"]

    if top_cats:
        lines.append("\n📊 Топ категории:")
        for i, (cat, amt) in enumerate(top_cats, 1):
            lines.append(f"{i}. {cat}: {format_amount(float(amt), 'UZS')}")

    return "\n".join(lines)

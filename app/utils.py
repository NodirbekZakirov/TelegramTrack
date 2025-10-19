import os
import re
from datetime import datetime, date, timedelta
from dateutil import tz

def get_timezone():
    tz_name = os.getenv("TZ", "Asia/Tashkent")
    return tz.gettz(tz_name)

def get_today() -> date:
    return datetime.now(get_timezone()).date()

def get_yesterday() -> date:
    return get_today() - timedelta(days=1)

def format_amount(amount: float, currency: str = "UZS") -> str:
    # защитимся от Decimal/строк
    try:
        amount = float(amount)
    except Exception:
        amount = 0.0
    if currency == "UZS":
        return f"{int(amount):,} {currency}".replace(",", " ")
    return f"{amount:,.2f} {currency}"

def parse_amount(text: str) -> float:
    """
    Устойчивый парсер суммы:
    - выбрасывает любые символы, кроме цифр и одной точки
    - не даёт 0 и слишком большие значения
    """
    try:
        if text is None:
            raise ValueError
        cleaned = re.sub(r"[^0-9.]", "", text.strip())
        # если несколько точек, оставим только первую
        if cleaned.count(".") > 1:
            first, *rest = cleaned.split(".")
            cleaned = first + "." + "".join(rest)
        if not cleaned or cleaned == ".":
            raise ValueError
        amount = float(cleaned)
        if not (0 < amount < 1e9):
            raise ValueError
        return amount
    except Exception:
        raise ValueError("Неверный формат суммы")

def parse_date(text: str) -> date:
    try:
        return datetime.strptime(text.strip(), "%Y-%m-%d").date()
    except Exception:
        raise ValueError("Неверный формат даты. Используйте YYYY-MM-DD")

def validate_category(category: str) -> bool:
    valid_categories = ["🍲 Еда", "🚕 Транспорт", "🧾 Коммуналка", "🛍 Покупки", "💊 Здоровье", "🗂 Другое"]
    return category in valid_categories

def format_expense_card(amount: float, currency: str, category: str, note: str, tx_date: date) -> str:
    lines = [
        f"💰 Сумма: {format_amount(amount, currency)}",
        f"📂 Категория: {category}",
    ]
    if note:
        lines.append(f"📝 Заметка: {note}")

    today = get_today()
    if tx_date == today:
        date_str = "Сегодня"
    elif tx_date == get_yesterday():
        date_str = "Вчера"
    else:
        date_str = tx_date.strftime("%Y-%m-%d")

    lines.append(f"📅 Дата: {date_str}")
    return "\n".join(lines)

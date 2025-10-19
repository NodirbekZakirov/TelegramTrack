from aiogram.types import ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton

def get_main_menu() -> ReplyKeyboardMarkup:
    keyboard = [
        [KeyboardButton(text="➕ Добавить расход")],
        [KeyboardButton(text="📅 Сегодня"), KeyboardButton(text="🗓 Месяц")],
        [KeyboardButton(text="↩️ Отменить последнюю"), KeyboardButton(text="📤 Экспорт")],
        [KeyboardButton(text="💡 Советы")]
    ]
    return ReplyKeyboardMarkup(keyboard=keyboard, resize_keyboard=True)

def get_amount_quick_buttons() -> InlineKeyboardMarkup:
    buttons = [
        [
            InlineKeyboardButton(text="1K", callback_data="amount:1000"),
            InlineKeyboardButton(text="5K", callback_data="amount:5000"),
            InlineKeyboardButton(text="10K", callback_data="amount:10000")
        ],
        [
            InlineKeyboardButton(text="20K", callback_data="amount:20000"),
            InlineKeyboardButton(text="50K", callback_data="amount:50000"),
            InlineKeyboardButton(text="100K", callback_data="amount:100000")
        ],
        [
            InlineKeyboardButton(text="🔢 Калькулятор", callback_data="calculator")
        ]
    ]
    return InlineKeyboardMarkup(inline_keyboard=buttons)

def get_calculator_keyboard(current: str = "") -> InlineKeyboardMarkup:
    buttons = [
        [
            InlineKeyboardButton(text="1", callback_data="calc:1"),
            InlineKeyboardButton(text="2", callback_data="calc:2"),
            InlineKeyboardButton(text="3", callback_data="calc:3")
        ],
        [
            InlineKeyboardButton(text="4", callback_data="calc:4"),
            InlineKeyboardButton(text="5", callback_data="calc:5"),
            InlineKeyboardButton(text="6", callback_data="calc:6")
        ],
        [
            InlineKeyboardButton(text="7", callback_data="calc:7"),
            InlineKeyboardButton(text="8", callback_data="calc:8"),
            InlineKeyboardButton(text="9", callback_data="calc:9")
        ],
        [
            InlineKeyboardButton(text="⌫", callback_data="calc:back"),
            InlineKeyboardButton(text="0", callback_data="calc:0"),
            InlineKeyboardButton(text="000", callback_data="calc:000")
        ],
        [
            InlineKeyboardButton(text=f"✅ Готово ({current or '0'})", callback_data="calc:done")
        ]
    ]
    return InlineKeyboardMarkup(inline_keyboard=buttons)

def get_currency_keyboard() -> InlineKeyboardMarkup:
    buttons = [
        [InlineKeyboardButton(text="UZS (сум)", callback_data="currency:UZS")]
    ]
    return InlineKeyboardMarkup(inline_keyboard=buttons)

def get_category_keyboard() -> InlineKeyboardMarkup:
    categories = [
        ("🍲 Еда", "category:🍲 Еда"),
        ("🚕 Транспорт", "category:🚕 Транспорт"),
        ("🧾 Коммуналка", "category:🧾 Коммуналка"),
        ("🛍 Покупки", "category:🛍 Покупки"),
        ("💊 Здоровье", "category:💊 Здоровье"),
        ("🗂 Другое", "category:🗂 Другое")
    ]
    buttons = [[InlineKeyboardButton(text=name, callback_data=data)] for name, data in categories]
    return InlineKeyboardMarkup(inline_keyboard=buttons)

def get_note_keyboard() -> InlineKeyboardMarkup:
    buttons = [
        [InlineKeyboardButton(text="Без заметки", callback_data="note:skip")],
        [InlineKeyboardButton(text="Добавить заметку", callback_data="note:add")]
    ]
    return InlineKeyboardMarkup(inline_keyboard=buttons)

def get_date_keyboard() -> InlineKeyboardMarkup:
    buttons = [
        [InlineKeyboardButton(text="Сегодня", callback_data="date:today")],
        [InlineKeyboardButton(text="Вчера", callback_data="date:yesterday")],
        [InlineKeyboardButton(text="Другая дата (YYYY-MM-DD)", callback_data="date:custom")]
    ]
    return InlineKeyboardMarkup(inline_keyboard=buttons)

def get_confirmation_keyboard() -> InlineKeyboardMarkup:
    buttons = [
        [
            InlineKeyboardButton(text="✅ Сохранить", callback_data="confirm:save"),
            InlineKeyboardButton(text="❌ Отмена", callback_data="confirm:cancel")
        ],
        [
            InlineKeyboardButton(text="✏️ Сумма", callback_data="edit:amount"),
            InlineKeyboardButton(text="✏️ Категория", callback_data="edit:category")
        ],
        [
            InlineKeyboardButton(text="✏️ Заметка", callback_data="edit:note"),
            InlineKeyboardButton(text="✏️ Дата", callback_data="edit:date")
        ]
    ]
    return InlineKeyboardMarkup(inline_keyboard=buttons)

def get_delete_confirmation_keyboard(expense_id: str) -> InlineKeyboardMarkup:
    buttons = [
        [
            InlineKeyboardButton(text="✅ Да, удалить", callback_data=f"delete:confirm:{expense_id}"),
            InlineKeyboardButton(text="❌ Отмена", callback_data="delete:cancel")
        ]
    ]
    return InlineKeyboardMarkup(inline_keyboard=buttons)

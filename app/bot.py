import os
from datetime import datetime
from aiogram import Bot, Dispatcher, Router, F
from aiogram.filters import Command, StateFilter
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.types import Message, CallbackQuery, BufferedInputFile

from app.keyboards import (
    get_main_menu, get_amount_quick_buttons, get_calculator_keyboard,
    get_currency_keyboard, get_category_keyboard, get_note_keyboard,
    get_date_keyboard, get_confirmation_keyboard, get_delete_confirmation_keyboard
)
from app.storage.supabase_store import SupabaseStore
from app.schemas import ExpenseIn
from app.utils import (
    get_today, get_yesterday, parse_amount, parse_date,
    format_amount, format_expense_card
)
from app.analytics import get_today_summary, get_month_summary
from app.advice import get_advice_text

bot = Bot(token=os.environ["TELEGRAM_BOT_TOKEN"])
storage = MemoryStorage()
dp = Dispatcher(storage=storage)
router = Router()
dp.include_router(router)

store = SupabaseStore()

class Add(StatesGroup):
    amount = State()
    currency = State()
    category = State()
    note = State()
    date = State()
    confirm = State()

@router.message(Command("start"))
async def cmd_start(message: Message, state: FSMContext):
    await state.clear()
    await message.answer(
        "👋 Добро пожаловать в Expense Tracker!\n\n"
        "Я помогу вам отслеживать расходы и анализировать траты.\n"
        "Выберите действие из меню ниже:",
        reply_markup=get_main_menu()
    )

@router.message(Command("help"))
async def cmd_help(message: Message):
    help_text = (
        "📖 Справка по боту:\n\n"
        "➕ Добавить расход - создать новую запись о расходе\n"
        "📅 Сегодня - сумма расходов за сегодня\n"
        "🗓 Месяц - сумма и топ категории за месяц\n"
        "↩️ Отменить последнюю - удалить последний расход\n"
        "📤 Экспорт - выгрузить расходы за месяц в CSV\n"
        "💡 Советы - получить рекомендации по тратам\n\n"
        "/start - вернуться в главное меню"
    )
    await message.answer(help_text)

@router.message(F.text == "➕ Добавить расход")
async def add_expense_start(message: Message, state: FSMContext):
    await state.set_state(Add.amount)
    await state.update_data(calculator_value="")
    await message.answer(
        "💰 Выберите сумму или используйте калькулятор:",
        reply_markup=get_amount_quick_buttons()
    )

    @router.callback_query(F.data.startswith("amount:"), StateFilter(Add.amount))
    async def amount_selected(callback: CallbackQuery, state: FSMContext):
        raw = callback.data.split(":", 1)[1]
        # Если это чистое число (в т.ч. "10000" или "10000.0") — берём как float.
        # Иначе — пропускаем через parse_amount (он сам выкинет всё лишнее и провалидирует).
        amount = float(raw) if raw.replace(".", "", 1).isdigit() else parse_amount(raw)

        await state.update_data(amount=amount)
        await state.set_state(Add.currency)
        await callback.message.edit_text(
            f"✅ Сумма: {format_amount(amount, 'UZS')}\n\n💱 Выберите валюту:",
            reply_markup=get_currency_keyboard()
        )
        await callback.answer()


@router.callback_query(F.data == "calculator", StateFilter(Add.amount))
async def show_calculator(callback: CallbackQuery, state: FSMContext):
    data = await state.get_data()
    calc_value = data.get("calculator_value", "")
    await callback.message.edit_text(
        "🔢 Введите сумму с помощью калькулятора:",
        reply_markup=get_calculator_keyboard(calc_value)
    )
    await callback.answer()

@router.callback_query(F.data.startswith("calc:"), StateFilter(Add.amount))
async def calculator_input(callback: CallbackQuery, state: FSMContext):
    data = await state.get_data()
    calc_value = data.get("calculator_value", "")
    action = callback.data.split(":")[1]
    
    if action == "done":
        if not calc_value:
            await callback.answer("❌ Введите сумму!", show_alert=True)
            return
        try:
            amount = parse_amount(calc_value)
            await state.update_data(amount=amount)
            await state.set_state(Add.currency)
            await callback.message.edit_text(
                f"✅ Сумма: {format_amount(amount, 'UZS')}\n\n💱 Выберите валюту:",
                reply_markup=get_currency_keyboard()
            )
        except ValueError as e:
            await callback.answer(f"❌ {str(e)}", show_alert=True)
            return
    elif action == "back":
        calc_value = calc_value[:-1] if calc_value else ""
        await state.update_data(calculator_value=calc_value)
        await callback.message.edit_reply_markup(reply_markup=get_calculator_keyboard(calc_value))
    else:
        calc_value += action
        await state.update_data(calculator_value=calc_value)
        await callback.message.edit_reply_markup(reply_markup=get_calculator_keyboard(calc_value))
    
    await callback.answer()

@router.callback_query(F.data.startswith("currency:"), StateFilter(Add.currency))
async def currency_selected(callback: CallbackQuery, state: FSMContext):
    currency = callback.data.split(":")[1]
    await state.update_data(currency=currency)
    await state.set_state(Add.category)
    await callback.message.edit_text(
        "📂 Выберите категорию:",
        reply_markup=get_category_keyboard()
    )
    await callback.answer()

@router.callback_query(F.data.startswith("category:"), StateFilter(Add.category))
async def category_selected(callback: CallbackQuery, state: FSMContext):
    category = callback.data.split(":", 1)[1]
    await state.update_data(category=category)
    await state.set_state(Add.note)
    await callback.message.edit_text(
        "📝 Добавить заметку?",
        reply_markup=get_note_keyboard()
    )
    await callback.answer()

@router.callback_query(F.data == "note:skip", StateFilter(Add.note))
async def note_skipped(callback: CallbackQuery, state: FSMContext):
    await state.update_data(note="")
    await state.set_state(Add.date)
    await callback.message.edit_text(
        "📅 Выберите дату расхода:",
        reply_markup=get_date_keyboard()
    )
    await callback.answer()

@router.callback_query(F.data == "note:add", StateFilter(Add.note))
async def note_add(callback: CallbackQuery, state: FSMContext):
    await callback.message.edit_text("📝 Напишите заметку (одно короткое сообщение):")
    await callback.answer()

@router.message(StateFilter(Add.note))
async def note_received(message: Message, state: FSMContext):
    note = message.text[:200] if message.text else ""
    await state.update_data(note=note)
    await state.set_state(Add.date)
    await message.answer(
        "📅 Выберите дату расхода:",
        reply_markup=get_date_keyboard()
    )

@router.callback_query(F.data == "date:today", StateFilter(Add.date))
async def date_today(callback: CallbackQuery, state: FSMContext):
    await state.update_data(tx_date=get_today())
    await show_confirmation(callback.message, state)
    await callback.answer()

@router.callback_query(F.data == "date:yesterday", StateFilter(Add.date))
async def date_yesterday(callback: CallbackQuery, state: FSMContext):
    await state.update_data(tx_date=get_yesterday())
    await show_confirmation(callback.message, state)
    await callback.answer()

@router.callback_query(F.data == "date:custom", StateFilter(Add.date))
async def date_custom(callback: CallbackQuery, state: FSMContext):
    await callback.message.edit_text("📅 Введите дату в формате YYYY-MM-DD (например, 2025-10-15):")
    await callback.answer()

@router.message(StateFilter(Add.date))
async def date_received(message: Message, state: FSMContext):
    try:
        tx_date = parse_date(message.text)
        await state.update_data(tx_date=tx_date)
        await show_confirmation(message, state)
    except ValueError as e:
        await message.answer(f"❌ {str(e)}\nПопробуйте еще раз:")

async def show_confirmation(message: Message, state: FSMContext):
    data = await state.get_data()
    card = format_expense_card(
        data["amount"],
        data["currency"],
        data["category"],
        data.get("note", ""),
        data["tx_date"]
    )
    await state.set_state(Add.confirm)
    
    if message.text:
        await message.answer(
            f"📋 Проверьте данные:\n\n{card}",
            reply_markup=get_confirmation_keyboard()
        )
    else:
        await message.edit_text(
            f"📋 Проверьте данные:\n\n{card}",
            reply_markup=get_confirmation_keyboard()
        )

@router.callback_query(F.data == "confirm:save", StateFilter(Add.confirm))
async def confirm_save(callback: CallbackQuery, state: FSMContext):
    data = await state.get_data()
    
    expense_in = ExpenseIn(
        user_id=callback.from_user.id,
        amount=data["amount"],
        currency=data["currency"],
        category=data["category"],
        note=data.get("note", ""),
        tx_date=data["tx_date"]
    )
    
    try:
        expense_out = await store.save(expense_in)
        today_total = await store.sum_today(callback.from_user.id, get_today())
        
        await callback.message.edit_text(
            f"✅ Расход сохранён!\n\n"
            f"{format_amount(expense_out.amount, expense_out.currency)} · {expense_out.category}\n"
            f"Сегодня: {format_amount(today_total, 'UZS')}"
        )
        await state.clear()
    except Exception as e:
        await callback.message.edit_text(f"❌ Ошибка при сохранении: {str(e)}")
        await state.clear()
    
    await callback.answer()

@router.callback_query(F.data == "confirm:cancel", StateFilter(Add.confirm))
async def confirm_cancel(callback: CallbackQuery, state: FSMContext):
    await state.clear()
    await callback.message.edit_text("❌ Отменено")
    await callback.answer()

@router.callback_query(F.data.startswith("edit:"), StateFilter(Add.confirm))
async def edit_field(callback: CallbackQuery, state: FSMContext):
    field = callback.data.split(":")[1]
    
    if field == "amount":
        await state.set_state(Add.amount)
        await callback.message.edit_text(
            "💰 Выберите новую сумму:",
            reply_markup=get_amount_quick_buttons()
        )
    elif field == "category":
        await state.set_state(Add.category)
        await callback.message.edit_text(
            "📂 Выберите новую категорию:",
            reply_markup=get_category_keyboard()
        )
    elif field == "note":
        await state.set_state(Add.note)
        await callback.message.edit_text(
            "📝 Добавить заметку?",
            reply_markup=get_note_keyboard()
        )
    elif field == "date":
        await state.set_state(Add.date)
        await callback.message.edit_text(
            "📅 Выберите новую дату:",
            reply_markup=get_date_keyboard()
        )
    
    await callback.answer()

@router.message(F.text == "📅 Сегодня")
async def show_today(message: Message):
    summary = await get_today_summary(store, message.from_user.id, get_today())
    await message.answer(summary)

@router.message(F.text == "🗓 Месяц")
async def show_month(message: Message):
    today = get_today()
    summary = await get_month_summary(store, message.from_user.id, today.year, today.month)
    await message.answer(summary)

@router.message(F.text == "↩️ Отменить последнюю")
async def cancel_last(message: Message):
    last_expense = await store.last_by_user(message.from_user.id)
    
    if not last_expense:
        await message.answer("❌ У вас нет расходов для удаления")
        return
    
    card = format_expense_card(
        last_expense.amount,
        last_expense.currency,
        last_expense.category,
        last_expense.note,
        last_expense.tx_date
    )
    
    await message.answer(
        f"🗑 Удалить этот расход?\n\n{card}",
        reply_markup=get_delete_confirmation_keyboard(last_expense.id)
    )

@router.callback_query(F.data.startswith("delete:confirm:"))
async def delete_confirmed(callback: CallbackQuery):
    expense_id = callback.data.split(":", 2)[2]
    try:
        await store.delete(expense_id)
        await callback.message.edit_text("✅ Расход удалён")
    except Exception as e:
        await callback.message.edit_text(f"❌ Ошибка при удалении: {str(e)}")
    await callback.answer()

@router.callback_query(F.data == "delete:cancel")
async def delete_cancelled(callback: CallbackQuery):
    await callback.message.edit_text("❌ Отменено")
    await callback.answer()

@router.message(F.text == "📤 Экспорт")
async def export_csv(message: Message):
    today = get_today()
    csv_data = await store.export_month_csv(message.from_user.id, today.year, today.month)
    
    if len(csv_data) <= 50:
        await message.answer("📭 Нет данных для экспорта за этот месяц")
        return
    
    file = BufferedInputFile(csv_data, filename=f"expenses_{today.year}_{today.month:02d}.csv")
    await message.answer_document(file, caption=f"📊 Экспорт расходов за {today.year}-{today.month:02d}")

@router.message(F.text == "💡 Советы")
@router.message(Command("advice"))
async def show_advice(message: Message):
    await message.answer("⏳ Анализирую ваши расходы...")
    
    try:
        total_30d = await store.sum_last_n_days(message.from_user.id, 30)
        top_cats = await store.top_categories_last_n_days(message.from_user.id, 30, limit=3)
        
        advice = await get_advice_text(total_30d, top_cats)
        await message.answer(advice)
    except Exception as e:
        await message.answer(f"❌ Ошибка при получении советов: {str(e)}")


@router.message(Command("start"))
async def cmd_start(message: Message, state: FSMContext):
    print("HANDLER: /start from", message.from_user.id)
    await state.clear()
    await message.answer(
        "👋 Добро пожаловать в Expense Tracker!\n\n"
        "Выберите действие из меню ниже:",
        reply_markup=get_main_menu()
    )

@router.message(F.text == "➕ Добавить расход")
async def add_expense_start(message: Message, state: FSMContext):
    print("HANDLER: add_expense_start", message.from_user.id)
    await state.set_state(Add.amount)
    await state.update_data(calculator_value="")
    await message.answer("💰 Выберите сумму или используйте калькулятор:",
                         reply_markup=get_amount_quick_buttons())

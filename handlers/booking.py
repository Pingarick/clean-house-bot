from aiogram import Router, F, types
from aiogram.filters import Command
from aiogram.types import CallbackQuery
from keyboards import (
    get_calendar_keyboard,
    get_time_slots_keyboard,
    get_confirm_keyboard,
    get_main_keyboard
)
from datetime import datetime, date
import logging

router = Router()

# Привязка к БД
db = None

def setup(database):
    global db
    db = database


@router.message(F.text == "📅 Записаться")
async def show_calendar(message: types.Message):
    """Показывает календарь на текущий месяц"""
    today = date.today()
    
    if db:
        await db.save_dialog(message.from_user.id, "user", "Открыл календарь записи")
    
    await message.answer(
        "📅 <b>Выберите дату уборки:</b>\n"
        "Доступные дни выделены числами.\n"
        "Прошедшие даты заблокированы.",
        reply_markup=get_calendar_keyboard(today.year, today.month),
        parse_mode="HTML"
    )


# ═══════════════════════════════════════════
# ОБРАБОТЧИКИ ИНЛАЙН-КАЛЕНДАРЯ
# ═══════════════════════════════════════════

@router.callback_query(F.data.startswith("prev_month:"))
async def prev_month_callback(callback: CallbackQuery):
    """Переключает календарь на предыдущий месяц"""
    _, year, month = callback.data.split(":")
    year, month = int(year), int(month)
    
    # Вычисляем предыдущий месяц
    if month == 1:
        month = 12
        year -= 1
    else:
        month -= 1
    
    # Проверяем, что не уходим в прошлое
    today = date.today()
    if year < today.year or (year == today.year and month < today.month):
        await callback.answer("Нельзя выбрать прошедший месяц", show_alert=True)
        return
    
    await callback.message.edit_reply_markup(
        reply_markup=get_calendar_keyboard(year, month)
    )
    await callback.answer()


@router.callback_query(F.data.startswith("next_month:"))
async def next_month_callback(callback: CallbackQuery):
    """Переключает календарь на следующий месяц"""
    _, year, month = callback.data.split(":")
    year, month = int(year), int(month)
    
    # Вычисляем следующий месяц
    if month == 12:
        month = 1
        year += 1
    else:
        month += 1
    
    # Ограничиваем: максимум 3 месяца вперёд
    today = date.today()
    max_date = today.replace(month=today.month + 3)
    if year > max_date.year or (year == max_date.year and month > max_date.month):
        await callback.answer("Запись открыта только на 3 месяца вперёд", show_alert=True)
        return
    
    await callback.message.edit_reply_markup(
        reply_markup=get_calendar_keyboard(year, month)
    )
    await callback.answer()


@router.callback_query(F.data.startswith("select_date:"))
async def select_date_callback(callback: CallbackQuery):
    """Показывает слоты времени на выбранную дату"""
    _, year, month, day = callback.data.split(":")
    year, month, day = int(year), int(month), int(day)
    
    selected_date = f"{year}-{month:02d}-{day:02d}"
    
    # Получаем занятые слоты из БД
    busy_slots = []
    if db:
        busy_slots = await db.get_busy_slots(selected_date)
    
    # Форматируем дату для красивого отображения
    month_names = [
        "", "января", "февраля", "марта", "апреля", "мая", "июня",
        "июля", "августа", "сентября", "октября", "ноября", "декабря"
    ]
    display_date = f"{day} {month_names[month]} {year}"
    
    await callback.message.edit_text(
        f"📅 <b>Выбрана дата:</b> {display_date}\n\n"
        "🕐 <b>Выберите удобное время:</b>\n"
        "🟢 — свободно | ❌ — занято",
        reply_markup=get_time_slots_keyboard(selected_date, busy_slots),
        parse_mode="HTML"
    )
    await callback.answer()


# ═══════════════════════════════════════════
# ОБРАБОТЧИКИ ВЫБОРА ВРЕМЕНИ
# ═══════════════════════════════════════════

@router.callback_query(F.data.startswith("select_time:"))
async def select_time_callback(callback: CallbackQuery):
    """Показывает подтверждение записи"""
    _, date_str, time_str = callback.data.split(":")
    
    # Форматируем для отображения
    year, month, day = date_str.split("-")
    month_names = [
        "", "января", "февраля", "марта", "апреля", "мая", "июня",
        "июля", "августа", "сентября", "октября", "ноября", "декабря"
    ]
    display_date = f"{int(day)} {month_names[int(month)]} {year}"
    
    await callback.message.edit_text(
        f"📋 <b>Проверьте детали записи:</b>\n\n"
        f"📅 <b>Дата:</b> {display_date}\n"
        f"🕐 <b>Время:</b> {time_str}\n\n"
        "Всё верно?",
        reply_markup=get_confirm_keyboard(date_str, time_str),
        parse_mode="HTML"
    )
    await callback.answer()


@router.callback_query(F.data.startswith("confirm:"))
async def confirm_booking(callback: CallbackQuery):
    """Подтверждает запись и сохраняет в БД"""
    _, date_str, time_str = callback.data.split(":")
    
    user_id = callback.from_user.id
    
    if not db:
        await callback.answer("Ошибка базы данных", show_alert=True)
        return
    
    # Создаём заявку в БД
    order_id = await db.create_order(
        user_id=user_id,
        service_type="Запись через бота",
        description=f"Дата: {date_str}, Время: {time_str}"
    )
    
    # Обновляем дату и время
    await db.update_order_datetime(order_id, date_str, time_str)
    
    # Форматируем дату
    year, month, day = date_str.split("-")
    month_names = [
        "", "января", "февраля", "марта", "апреля", "мая", "июня",
        "июля", "августа", "сентября", "октября", "ноября", "декабря"
    ]
    display_date = f"{int(day)} {month_names[int(month)]} {year}"
    
    await callback.message.edit_text(
        f"✅ <b>Запись подтверждена!</b>\n\n"
        f"📅 <b>Дата:</b> {display_date}\n"
        f"🕐 <b>Время:</b> {time_str}\n"
        f"🔢 <b>Номер заявки:</b> #{order_id}\n\n"
        "Мы свяжемся с вами для уточнения деталей.\n"
        "<i>Статус заявки можно посмотреть в «📋 Мои заявки».</i>",
        parse_mode="HTML"
    )
    
    # Сохраняем в историю
    await db.save_dialog(user_id, "user", f"Записался на {date_str} в {time_str}")
    
    await callback.answer("✅ Запись создана!", show_alert=True)


# ═══════════════════════════════════════════
# НАВИГАЦИЯ
# ═══════════════════════════════════════════

@router.callback_query(F.data == "back_to_calendar")
async def back_to_calendar(callback: CallbackQuery):
    """Возвращает к календарю"""
    today = date.today()
    await callback.message.edit_text(
        "📅 <b>Выберите дату уборки:</b>",
        reply_markup=get_calendar_keyboard(today.year, today.month),
        parse_mode="HTML"
    )
    await callback.answer()


@router.callback_query(F.data == "back_to_calendar_menu")
async def back_to_calendar_menu(callback: CallbackQuery):
    """Возвращает к начальному экрану записи (удаляет инлайн-сообщение)"""
    await callback.message.delete()
    await callback.message.answer(
        "Вы вернулись в главное меню.",
        reply_markup=get_main_keyboard()
    )
    await callback.answer()


@router.callback_query(F.data == "back_to_main_menu")
async def back_to_main_menu(callback: CallbackQuery):
    """Возвращает в главное меню"""
    await callback.message.delete()
    await callback.message.answer(
        "Вы в главном меню. Выберите действие:",
        reply_markup=get_main_keyboard()
    )
    await callback.answer()


@router.callback_query(F.data == "ignore")
async def ignore_callback(callback: CallbackQuery):
    """Заглушка для некликабельных кнопок"""
    await callback.answer()
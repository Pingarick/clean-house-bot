from aiogram import Router, F, types
from aiogram.filters import Command
from aiogram.types import InlineKeyboardMarkup
from aiogram.utils.keyboard import InlineKeyboardBuilder
from config import ADMIN_IDS

router = Router()

db = None

def setup(database):
    global db
    db = database


# ═══════════════════════════════════════════
# ПРОВЕРКА НА АДМИНА
# ═══════════════════════════════════════════

def is_admin(user_id: int) -> bool:
    """Проверяет, есть ли пользователь в списке админов"""
    return user_id in ADMIN_IDS


# ═══════════════════════════════════════════
# ГЛАВНОЕ МЕНЮ АДМИНКИ
# ═══════════════════════════════════════════

def get_admin_keyboard() -> InlineKeyboardMarkup:
    """Клавиатура админ-панели"""
    builder = InlineKeyboardBuilder()
    builder.button(text="📋 Все заявки", callback_data="admin_orders_all")
    builder.button(text="🆕 Новые заявки", callback_data="admin_orders_new")
    builder.button(text="✅ Подтверждённые", callback_data="admin_orders_confirmed")
    builder.button(text="📅 Блокировка дней", callback_data="admin_block_day")
    builder.button(text="📊 Статистика", callback_data="admin_stats")
    builder.button(text="❌ Закрыть", callback_data="admin_close")
    builder.adjust(2)
    return builder.as_markup()


@router.message(Command("admin"))
async def cmd_admin(message: types.Message):
    """Вход в админ-панель"""
    if not is_admin(message.from_user.id):
        await message.answer("⛔ У вас нет доступа к админ-панели.")
        return
    
    await message.answer(
        "👑 <b>Админ-панель «Чистый Дом»</b>\n\n"
        "Выберите действие:",
        reply_markup=get_admin_keyboard(),
        parse_mode="HTML"
    )


# ═══════════════════════════════════════════
# ПРОСМОТР ЗАЯВОК
# ═══════════════════════════════════════════

@router.callback_query(F.data == "admin_orders_all")
async def show_all_orders(callback: types.CallbackQuery):
    """Показывает все заявки"""
    if not is_admin(callback.from_user.id):
        await callback.answer("⛔ Нет доступа", show_alert=True)
        return
    
    if not db:
        await callback.answer("Ошибка базы данных", show_alert=True)
        return
    
    orders = await db.get_all_orders()
    
    if not orders:
        await callback.message.edit_text(
            "📋 <b>Заявок пока нет</b>",
            reply_markup=get_admin_keyboard(),
            parse_mode="HTML"
        )
        await callback.answer()
        return
    
    text = "📋 <b>Последние заявки:</b>\n\n"
    
    for order in orders[:10]:  # Показываем последние 10
        status_emoji = {
            "new": "🆕",
            "confirmed": "✅",
            "done": "🏁",
            "cancelled": "❌"
        }.get(order["status"], "❓")
        
        text += (
            f"🔢 <b>#{order['order_id']}</b> {status_emoji}\n"
            f"   👤 user_id: {order['user_id']}\n"
            f"   🧹 {order['service_type'] or '—'}\n"
            f"   📅 {order['order_date'] or '—'} | 🕐 {order['order_time'] or '—'}\n"
            f"   💰 {order['price'] or '—'} руб.\n\n"
        )
    
    # Кнопки управления заявками
    builder = InlineKeyboardBuilder()
    for order in orders[:5]:  # Кнопки для первых 5
        builder.button(
            text=f"✏️ Заявка #{order['order_id']}",
            callback_data=f"admin_edit_order:{order['order_id']}"
        )
    builder.button(text="🔙 Назад", callback_data="admin_back")
    builder.adjust(1)
    
    await callback.message.edit_text(text, reply_markup=builder.as_markup(), parse_mode="HTML")
    await callback.answer()


@router.callback_query(F.data == "admin_orders_new")
async def show_new_orders(callback: types.CallbackQuery):
    """Показывает только новые заявки"""
    if not is_admin(callback.from_user.id):
        await callback.answer("⛔ Нет доступа", show_alert=True)
        return
    
    if not db:
        await callback.answer("Ошибка базы данных", show_alert=True)
        return
    
    all_orders = await db.get_all_orders()
    new_orders = [o for o in all_orders if o["status"] == "new"]
    
    if not new_orders:
        await callback.message.edit_text(
            "🆕 <b>Новых заявок нет</b>",
            reply_markup=get_admin_keyboard(),
            parse_mode="HTML"
        )
        await callback.answer()
        return
    
    text = "🆕 <b>Новые заявки:</b>\n\n"
    
    for order in new_orders[:10]:
        text += (
            f"🔢 <b>#{order['order_id']}</b>\n"
            f"   👤 user_id: {order['user_id']}\n"
            f"   🧹 {order['service_type'] or '—'}\n"
            f"   📅 {order['order_date'] or '—'} | 🕐 {order['order_time'] or '—'}\n\n"
        )
    
    builder = InlineKeyboardBuilder()
    for order in new_orders[:5]:
        builder.button(
            text=f"✏️ Заявка #{order['order_id']}",
            callback_data=f"admin_edit_order:{order['order_id']}"
        )
    builder.button(text="🔙 Назад", callback_data="admin_back")
    builder.adjust(1)
    
    await callback.message.edit_text(text, reply_markup=builder.as_markup(), parse_mode="HTML")
    await callback.answer()


@router.callback_query(F.data == "admin_orders_confirmed")
async def show_confirmed_orders(callback: types.CallbackQuery):
    """Показывает подтверждённые заявки"""
    if not is_admin(callback.from_user.id):
        await callback.answer("⛔ Нет доступа", show_alert=True)
        return
    
    if not db:
        await callback.answer("Ошибка базы данных", show_alert=True)
        return
    
    all_orders = await db.get_all_orders()
    confirmed = [o for o in all_orders if o["status"] == "confirmed"]
    
    if not confirmed:
        await callback.message.edit_text(
            "✅ <b>Подтверждённых заявок нет</b>",
            reply_markup=get_admin_keyboard(),
            parse_mode="HTML"
        )
        await callback.answer()
        return
    
    text = "✅ <b>Подтверждённые заявки:</b>\n\n"
    
    for order in confirmed[:10]:
        text += (
            f"🔢 <b>#{order['order_id']}</b>\n"
            f"   👤 user_id: {order['user_id']}\n"
            f"   📅 {order['order_date']} | 🕐 {order['order_time']}\n\n"
        )
    
    builder = InlineKeyboardBuilder()
    for order in confirmed[:5]:
        builder.button(
            text=f"✅ Готово #{order['order_id']}",
            callback_data=f"admin_status:{order['order_id']}:done"
        )
    builder.button(text="🔙 Назад", callback_data="admin_back")
    builder.adjust(1)
    
    await callback.message.edit_text(text, reply_markup=builder.as_markup(), parse_mode="HTML")
    await callback.answer()


# ═══════════════════════════════════════════
# ИЗМЕНЕНИЕ СТАТУСА ЗАЯВКИ
# ═══════════════════════════════════════════

@router.callback_query(F.data.startswith("admin_edit_order:"))
async def edit_order(callback: types.CallbackQuery):
    """Показывает меню изменения заявки"""
    if not is_admin(callback.from_user.id):
        await callback.answer("⛔ Нет доступа", show_alert=True)
        return
    
    order_id = int(callback.data.split(":")[1])
    
    builder = InlineKeyboardBuilder()
    builder.button(
        text="✅ Подтвердить",
        callback_data=f"admin_status:{order_id}:confirmed"
    )
    builder.button(
        text="🏁 Выполнена",
        callback_data=f"admin_status:{order_id}:done"
    )
    builder.button(
        text="❌ Отменить",
        callback_data=f"admin_status:{order_id}:cancelled"
    )
    builder.button(text="🔙 К списку", callback_data="admin_orders_all")
    builder.adjust(2)
    
    await callback.message.edit_text(
        f"✏️ <b>Изменить статус заявки #{order_id}</b>\n\n"
        "Выберите новый статус:",
        reply_markup=builder.as_markup(),
        parse_mode="HTML"
    )
    await callback.answer()


@router.callback_query(F.data.startswith("admin_status:"))
async def change_status(callback: types.CallbackQuery):
    """Меняет статус заявки"""
    if not is_admin(callback.from_user.id):
        await callback.answer("⛔ Нет доступа", show_alert=True)
        return
    
    _, order_id, status = callback.data.split(":")
    order_id = int(order_id)
    
    status_names = {
        "new": "Новая",
        "confirmed": "Подтверждена ✅",
        "done": "Выполнена 🏁",
        "cancelled": "Отменена ❌"
    }
    
    if db:
        await db.update_order_status(order_id, status)
        await callback.answer(f"Статус изменён: {status_names.get(status, status)}", show_alert=True)
    
    # Возвращаемся к списку заявок
    await show_all_orders(callback)


# ═══════════════════════════════════════════
# СТАТИСТИКА
# ═══════════════════════════════════════════

@router.callback_query(F.data == "admin_stats")
async def show_stats(callback: types.CallbackQuery):
    """Показывает статистику"""
    if not is_admin(callback.from_user.id):
        await callback.answer("⛔ Нет доступа", show_alert=True)
        return
    
    if not db:
        await callback.answer("Ошибка базы данных", show_alert=True)
        return
    
    stats = await db.get_stats()
    
    text = (
        "📊 <b>Статистика «Чистый Дом»</b>\n\n"
        f"👥 <b>Всего пользователей:</b> {stats['total_users']}\n"
        f"📋 <b>Всего заявок:</b> {stats['total_orders']}\n"
        f"🆕 <b>Новых:</b> {stats['new_orders']}\n"
        f"✅ <b>Подтверждённых:</b> {stats['confirmed_orders']}\n"
        f"🏁 <b>Выполненных:</b> {stats['done_orders']}\n"
    )
    
    builder = InlineKeyboardBuilder()
    builder.button(text="🔙 Назад", callback_data="admin_back")
    
    await callback.message.edit_text(text, reply_markup=builder.as_markup(), parse_mode="HTML")
    await callback.answer()

# ═══════════════════════════════════════════
# БЛОКИРОВКА ДНЕЙ
# ═══════════════════════════════════════════

@router.callback_query(F.data == "admin_block_day")
async def block_day_start(callback: types.CallbackQuery):
    """Начало блокировки дня — просит ввести дату"""
    if not is_admin(callback.from_user.id):
        await callback.answer("⛔ Нет доступа", show_alert=True)
        return
    
    # Показываем инструкцию
    builder = InlineKeyboardBuilder()
    builder.button(text="🔙 Назад", callback_data="admin_back")
    
    await callback.message.edit_text(
        "📅 <b>Блокировка дня</b>\n\n"
        "Отправьте дату в формате <b>ГГГГ-ММ-ДД</b>\n"
        "<i>Например: 2026-05-01</i>\n\n"
        "Или напишите <b>/unblock ГГГГ-ММ-ДД</b> для разблокировки.",
        reply_markup=builder.as_markup(),
        parse_mode="HTML"
    )
    await callback.answer()


@router.message(Command("block"))
async def cmd_block_day(message: types.Message):
    """Блокирует день. Формат: /block 2026-05-01 Причина"""
    if not is_admin(message.from_user.id):
        await message.answer("⛔ Нет доступа")
        return
    
    if not db:
        await message.answer("Ошибка базы данных")
        return
    
    # Разбираем команду: /block 2026-05-01 Выходной
    parts = message.text.split(maxsplit=2)
    
    if len(parts) < 2:
        await message.answer(
            "⚠️ Укажите дату в формате:\n"
            "<code>/block 2026-05-01</code>\n"
            "Или с причиной:\n"
            "<code>/block 2026-05-01 Выходной день</code>",
            parse_mode="HTML"
        )
        return
    
    date_str = parts[1]
    reason = parts[2] if len(parts) > 2 else "Не указана"
    
    # Простая проверка формата даты
    try:
        from datetime import datetime
        datetime.strptime(date_str, "%Y-%m-%d")
    except ValueError:
        await message.answer("❌ Неверный формат даты. Используйте ГГГГ-ММ-ДД")
        return
    
    await db.block_day(date_str, reason, message.from_user.id)
    
    await message.answer(
        f"✅ <b>День заблокирован!</b>\n\n"
        f"📅 Дата: <b>{date_str}</b>\n"
        f"📝 Причина: {reason}\n\n"
        "Клиенты не смогут записаться на эту дату.",
        parse_mode="HTML"
    )


@router.message(Command("unblock"))
async def cmd_unblock_day(message: types.Message):
    """Разблокирует день. Формат: /unblock 2026-05-01"""
    if not is_admin(message.from_user.id):
        await message.answer("⛔ Нет доступа")
        return
    
    if not db:
        await message.answer("Ошибка базы данных")
        return
    
    parts = message.text.split()
    
    if len(parts) < 2:
        await message.answer(
            "⚠️ Укажите дату:\n"
            "<code>/unblock 2026-05-01</code>",
            parse_mode="HTML"
        )
        return
    
    date_str = parts[1]
    
    await db.unblock_day(date_str)
    
    await message.answer(
        f"✅ День <b>{date_str}</b> разблокирован!",
        parse_mode="HTML"
    )


@router.message(Command("blocked"))
async def cmd_blocked_list(message: types.Message):
    """Показывает список заблокированных дней"""
    if not is_admin(message.from_user.id):
        await message.answer("⛔ Нет доступа")
        return
    
    if not db:
        await message.answer("Ошибка базы данных")
        return
    
    blocked = await db.get_blocked_days()
    
    if not blocked:
        await message.answer("✅ Заблокированных дней нет.")
        return
    
    text = "📅 <b>Заблокированные дни:</b>\n\n"
    for day in blocked:
        text += f"• <b>{day['date']}</b> — {day['reason']}\n"
    
    await message.answer(text, parse_mode="HTML")

# ═══════════════════════════════════════════
# НАВИГАЦИЯ
# ═══════════════════════════════════════════

@router.callback_query(F.data == "admin_back")
async def admin_back(callback: types.CallbackQuery):
    """Возврат в главное меню админки"""
    if not is_admin(callback.from_user.id):
        await callback.answer("⛔ Нет доступа", show_alert=True)
        return
    
    await callback.message.edit_text(
        "👑 <b>Админ-панель «Чистый Дом»</b>\n\n"
        "Выберите действие:",
        reply_markup=get_admin_keyboard(),
        parse_mode="HTML"
    )
    await callback.answer()


@router.callback_query(F.data == "admin_close")
async def admin_close(callback: types.CallbackQuery):
    """Закрывает админ-панель"""
    await callback.message.delete()
    await callback.answer("Админ-панель закрыта")
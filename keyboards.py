from aiogram.types import ReplyKeyboardMarkup, InlineKeyboardMarkup
from aiogram.utils.keyboard import ReplyKeyboardBuilder, InlineKeyboardBuilder
import calendar
from datetime import datetime, date


# ═══════════════════════════════════════════
# ОБЫЧНЫЕ КЛАВИАТУРЫ (ReplyKeyboard)
# ═══════════════════════════════════════════

def get_main_keyboard() -> ReplyKeyboardMarkup:
    """Главное меню бота"""
    builder = ReplyKeyboardBuilder()
    builder.button(text="🧹 Каталог услуг")
    builder.button(text="📅 Записаться")
    builder.button(text="📋 Мои заявки")
    builder.button(text="💬 Контакты")
    builder.adjust(2)
    return builder.as_markup(resize_keyboard=True)


def get_services_keyboard() -> ReplyKeyboardMarkup:
    """Меню категорий услуг"""
    builder = ReplyKeyboardBuilder()
    builder.button(text="🏠 Поддерживающая уборка")
    builder.button(text="🧽 Генеральная уборка")
    builder.button(text="🔨 После ремонта")
    builder.button(text="🪟 Мытьё окон")
    builder.button(text="🍳 Кухня и техника")
    builder.button(text="🤖 ИИ-расчёт")
    builder.button(text="🔙 Главное меню")
    builder.adjust(2)
    return builder.as_markup(resize_keyboard=True)


# ═══════════════════════════════════════════
# ИНЛАЙН-КЛАВИАТУРЫ (InlineKeyboard)
# ═══════════════════════════════════════════
def get_calendar_keyboard(year: int, month: int) -> InlineKeyboardMarkup:
    """
    Создаёт инлайн-календарь на указанный месяц.
    """
    builder = InlineKeyboardBuilder()
    
    # Русские названия месяцев
    months_ru = [
        "", "Январь", "Февраль", "Март", "Апрель", "Май", "Июнь",
        "Июль", "Август", "Сентябрь", "Октябрь", "Ноябрь", "Декабрь"
    ]
    month_name = months_ru[month]
    
    # Заголовок с месяцем и годом
    builder.button(
        text=f"📅 {month_name} {year}",
        callback_data="ignore"
    )
    
    # Стрелки переключения месяцев
    builder.button(text="◀️", callback_data=f"prev_month:{year}:{month}")
    builder.button(text="▶️", callback_data=f"next_month:{year}:{month}")
    
    # Дни недели на русском
    days_header = ["Пн", "Вт", "Ср", "Чт", "Пт", "Сб", "Вс"]
    for day in days_header:
        builder.button(text=day, callback_data="ignore")
    
    # Получаем матрицу дней месяца
    cal = calendar.monthcalendar(year, month)
    today = date.today()
    
    for week in cal:
        for day in week:
            if day == 0:
                builder.button(text=" ", callback_data="ignore")
            else:
                current_date = date(year, month, day)
                if current_date < today:
                    builder.button(text="❌", callback_data="ignore")
                else:
                    builder.button(
                        text=str(day),
                        callback_data=f"select_date:{year}:{month}:{day}"
                    )
    
    # Кнопка возврата
    builder.button(text="🔙 Назад", callback_data="back_to_calendar_menu")
    
    builder.adjust(3, 7, 7, 7, 7, 7, 7, 1)
    
    return builder.as_markup()


def get_time_slots_keyboard(selected_date: str, busy_slots: list = None) -> InlineKeyboardMarkup:
    """
    Создаёт клавиатуру для выбора времени.
    """
    if busy_slots is None:
        busy_slots = []
    
    builder = InlineKeyboardBuilder()
    
    all_slots = ["9:00", "11:00", "13:00", "15:00", "17:00", "19:00"]
    
    builder.button(
        text=f"🕐 Выберите время на {selected_date}:",
        callback_data="ignore"
    )
    
    for slot in all_slots:
        if slot in busy_slots:
            builder.button(text=f"❌ {slot} (занято)", callback_data="ignore")
        else:
            builder.button(
                text=f"🟢 {slot}",
                callback_data=f"select_time:{selected_date}:{slot}"
            )
    
    builder.button(text="🔙 Назад к календарю", callback_data="back_to_calendar")
    builder.button(text="🔙 Главное меню", callback_data="back_to_main_menu")
    
    builder.adjust(1, 2, 2, 2, 2)
    
    return builder.as_markup()


def get_confirm_keyboard(date: str, time: str) -> InlineKeyboardMarkup:
    """Клавиатура подтверждения записи"""
    builder = InlineKeyboardBuilder()
    
    builder.button(text="✅ Подтвердить запись", callback_data=f"confirm:{date}:{time}")
    builder.button(text="❌ Отменить", callback_data="back_to_calendar")
    
    builder.adjust(1)
    
    return builder.as_markup()
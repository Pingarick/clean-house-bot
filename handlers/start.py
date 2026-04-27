from aiogram import Router, types
from aiogram.filters import Command
from keyboards import get_main_keyboard

router = Router()

db = None

def setup(database):
    global db
    db = database

@router.message(Command("start"))
async def cmd_start(message: types.Message):
    # Сохраняем пользователя в БД
    if db:
        await db.add_or_update_user(
            user_id=message.from_user.id,
            username=message.from_user.username,
            first_name=message.from_user.first_name,
            last_name=message.from_user.last_name
        )
    
    # Приветствие с именем пользователя
    user_name = message.from_user.first_name or "Друг"
    
    await message.answer(
        f"👋 <b>Привет, {user_name}!</b>\n\n"
        "Рады видеть вас в <b>«Чистый Дом»</b> — мы делаем уборку лёгкой, "
        "а дома и офисы — сияющими ✨\n\n"
        "🧑‍🔧 <b>Почему выбирают нас:</b>\n"
        "• Обученные мастера с опытом от 3 лет\n"
        "• Безопасная химия и современное оборудование\n"
        "• Страховка имущества до 500 000 ₽\n"
        "• Средний рейтинг на картах — 4.9 ⭐\n\n"
        "👇 <b>Что можно сделать прямо сейчас:</b>\n"
        "🧹 <b>Каталог услуг</b> — посмотрите примеры и цены\n"
        "🤖 <b>ИИ-расчёт</b> — опишите задачу, и я подберу тариф\n"
        "📅 <b>Записаться</b> — выберите удобную дату и время\n\n"
        "<i>Готовы навести чистоту? Жмите на кнопку!</i>",
        reply_markup=get_main_keyboard(),
        parse_mode="HTML"
    )
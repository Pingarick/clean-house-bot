from aiogram import Router, F, types
from keyboards import get_main_keyboard

router = Router()

db = None

def setup(database):
    global db
    db = database

@router.message(F.text == "📋 Мои заявки")
async def process_my_orders(message: types.Message):
    if not db:
        await message.answer("⚠️ База данных временно недоступна")
        return
    
    orders = await db.get_user_orders(message.from_user.id)
    
    if not orders:
        await message.answer(
            "📋 <b>У вас пока нет заявок</b>\n\n"
            "Выберите услугу в каталоге и запишитесь на удобное время.",
            parse_mode="HTML"
        )
        return
    
    text = "📋 <b>Ваши последние заявки:</b>\n\n"
    
    for i, order in enumerate(orders, 1):
        status_emoji = {
            "new": "🆕",
            "confirmed": "✅",
            "done": "🏁",
            "cancelled": "❌"
        }.get(order["status"], "❓")
        
        text += f"{i}. {status_emoji} <b>{order['service_type'] or 'Без категории'}</b>\n"
        text += f"   📅 {order['order_date'] or 'Дата не указана'}\n"
        text += f"   💰 {order['price'] or 'Цена не указана'} руб.\n"
        text += f"   📌 Статус: {order['status']}\n\n"
    
    await message.answer(text, parse_mode="HTML")
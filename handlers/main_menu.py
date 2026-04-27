from aiogram import Router, F, types
from keyboards import get_main_keyboard, get_services_keyboard
from services.deepseek_client import analyze_cleaning_request

router = Router()

# Привязка к БД (заполнится из main.py)
db = None

def setup(database):
    global db
    db = database


# ═══════════════════════════════════════════
# ГЛАВНОЕ МЕНЮ
# ═══════════════════════════════════════════

@router.message(F.text == "🧹 Каталог услуг")
async def show_catalog(message: types.Message):
    """Показываем меню с категориями услуг"""
    if db:
        await db.save_dialog(message.from_user.id, "user", "Открыл каталог услуг")
    
    await message.answer(
        "🧹 <b>Что мы умеем:</b>\n\n"
        "Выберите категорию — покажем состав работ и цены.\n\n"
        "💡 <i>Совет: нажмите «🤖 ИИ-расчёт», если хотите просто "
        "описать задачу своими словами — я сам всё подберу.</i>",
        reply_markup=get_services_keyboard(),
        parse_mode="HTML"
    )


@router.message(F.text == "📅 Записаться")
async def process_book(message: types.Message):
    if db:
        await db.save_dialog(message.from_user.id, "user", "Нажал «Записаться»")
    
    await message.answer(
        "📅 <b>Выберите дату и время</b>\n\n"
        "Откроется календарь, где вы сможете:\n"
        "• Выбрать удобный день\n"
        "• Посмотреть свободные слоты\n"
        "• Сразу забронировать уборку\n\n"
        "<i>Нажмите кнопку ниже, чтобы продолжить 👇</i>",
        parse_mode="HTML"
    )


@router.message(F.text == "📋 Мои заявки")
async def process_my_orders(message: types.Message):
    """Показывает заявки пользователя из базы"""
    if not db:
        await message.answer("⚠️ База данных временно недоступна")
        return
    
    orders = await db.get_user_orders(message.from_user.id)
    
    if not orders:
        await message.answer(
            "📋 <b>У вас пока нет заявок</b>\n\n"
            "Но это легко исправить!\n"
            "Выберите услугу в каталоге и запишитесь на удобное время ✨",
            parse_mode="HTML"
        )
        return
    
    text = "📋 <b>Ваши заявки:</b>\n\n"
    
    for i, order in enumerate(orders, 1):
        status_emoji = {
            "new": "🆕",
            "confirmed": "✅",
            "done": "🏁",
            "cancelled": "❌"
        }.get(order["status"], "❓")
        
        status_text = {
            "new": "Новая",
            "confirmed": "Подтверждена",
            "done": "Выполнена",
            "cancelled": "Отменена"
        }.get(order["status"], "Неизвестно")
        
        text += f"{i}. {status_emoji} <b>{order['service_type'] or 'Без категории'}</b>\n"
        text += f"   📅 {order['order_date'] or 'Дата не указана'}\n"
        text += f"   🕐 {order['order_time'] or '—'}\n"
        text += f"   💰 {order['price'] or '—'} руб.\n"
        text += f"   📌 Статус: {status_text}\n\n"
    
    text += "<i>По всем вопросам пишите или звоните — мы на связи 💬</i>"
    
    await message.answer(text, parse_mode="HTML")


@router.message(F.text == "💬 Контакты")
async def process_contacts(message: types.Message):
    if db:
        await db.save_dialog(message.from_user.id, "user", "Посмотрел контакты")
    
    await message.answer(
        "📞 <b>Всегда на связи!</b>\n\n"
        "📱 <b>Телефон:</b> +7 999 123-45-67\n"
        "💬 <b>WhatsApp:</b> +7 999 123-45-67\n"
        "📧 <b>Email:</b> hello@чистый-дом.рф\n\n"
        "📍 <b>Ждём вас по адресу:</b>\n"
        "ул. Чистоты, д. 1, офис 302\n\n"
        "⏰ <b>Работаем:</b>\n"
        "Пн–Вс с 9:00 до 21:00\n"
        "Принимаем заказы круглосуточно через бота 🤖\n\n"
        "🌐 <b>Сайт:</b> чистый-дом.рф\n"
        "📸 <b>Instagram:</b> @cleanhouse",
        parse_mode="HTML"
    )


# ═══════════════════════════════════════════
# КАТАЛОГ УСЛУГ
# ═══════════════════════════════════════════

@router.message(F.text == "🏠 Поддерживающая уборка")
async def service_regular(message: types.Message):
    if db:
        await db.save_dialog(message.from_user.id, "user", "Смотрит: Поддерживающая уборка")
    
    text = (
        "🏠 <b>Поддерживающая уборка</b>\n\n"
        "Идеально для тех, кто хочет держать дом в чистоте без лишних усилий.\n\n"
        "<b>Что входит:</b>\n"
        "✅ Влажная уборка полов\n"
        "✅ Протирка всех поверхностей\n"
        "✅ Чистка зеркал и стеклянных поверхностей\n"
        "✅ Уборка санузла\n"
        "✅ Вынос мусора\n\n"
        "<b>Стоимость:</b>\n"
        "• Студия — от 1 500 ₽\n"
        "• 1-комнатная — от 2 000 ₽\n"
        "• 2-комнатная — от 2 500 ₽\n"
        "• 3-комнатная — от 3 000 ₽\n\n"
        "<i>Точную цену рассчитает ИИ после описания квартиры.</i>"
    )
    await message.answer(text, parse_mode="HTML")


@router.message(F.text == "🧽 Генеральная уборка")
async def service_deep(message: types.Message):
    if db:
        await db.save_dialog(message.from_user.id, "user", "Смотрит: Генеральная уборка")
    
    text = (
        "🧽 <b>Генеральная уборка</b>\n\n"
        "Полное наведение порядка — каждый угол заблестит.\n\n"
        "<b>Что входит дополнительно к поддерживающей:</b>\n"
        "✅ Мытьё внутри шкафов и ящиков\n"
        "✅ Чистка бытовой техники снаружи\n"
        "✅ Мытьё радиаторов, дверей и плинтусов\n"
        "✅ Удаление налёта с сантехники\n"
        "✅ Влажная чистка мягкой мебели\n\n"
        "<b>Стоимость:</b>\n"
        "• Студия — от 3 500 ₽\n"
        "• 1-комнатная — от 4 500 ₽\n"
        "• 2-комнатная — от 5 500 ₽\n"
        "• 3-комнатная — от 6 500 ₽\n\n"
        "<i>Для квартир большей площади — индивидуальный расчёт.</i>"
    )
    await message.answer(text, parse_mode="HTML")


@router.message(F.text == "🔨 После ремонта")
async def service_renovation(message: types.Message):
    if db:
        await db.save_dialog(message.from_user.id, "user", "Смотрит: После ремонта")
    
    text = (
        "🔨 <b>Уборка после ремонта</b>\n\n"
        "Избавим от строительной пыли за один раз. Въедливую пыль "
        "собираем профессиональными пылесосами с HEPA-фильтрами.\n\n"
        "<b>Что входит:</b>\n"
        "✅ Удаление строительной пыли со всех поверхностей\n"
        "✅ Мытьё полов и стен (доступные участки)\n"
        "✅ Чистка оконных рам и подоконников\n"
        "✅ Очистка осветительных приборов\n"
        "✅ Влажная уборка в 2–3 цикла\n"
        "✅ Вынос строительного мусора (до 10 кг)\n\n"
        "<b>Стоимость:</b> от 5 000 ₽ (зависит от площади)\n\n"
        "<i>Нужен осмотр или фото для точной оценки — мы свяжемся после заявки.</i>"
    )
    await message.answer(text, parse_mode="HTML")


@router.message(F.text == "🪟 Мытьё окон")
async def service_windows(message: types.Message):
    if db:
        await db.save_dialog(message.from_user.id, "user", "Смотрит: Мытьё окон")
    
    text = (
        "🪟 <b>Мытьё окон и балконов</b>\n\n"
        "Прозрачность без разводов даже на солнечной стороне. "
        "Работаем с профессиональным инвентарём и безопасной химией.\n\n"
        "<b>Что входит:</b>\n"
        "✅ Мытьё стёкол с двух сторон\n"
        "✅ Чистка рам и подоконников\n"
        "✅ Очистка москитных сеток\n"
        "✅ Полировка фурнитуры\n\n"
        "<b>Стоимость:</b>\n"
        "• 1 окно (стандартное) — 500 ₽\n"
        "• Балконный блок — 1 200 ₽\n"
        "• Панорамное окно — от 1 500 ₽\n"
        "• Лоджия под ключ — от 2 500 ₽\n\n"
        "<i>При заказе от 3 окон — скидка 10%.</i>"
    )
    await message.answer(text, parse_mode="HTML")


@router.message(F.text == "🍳 Кухня и техника")
async def service_kitchen(message: types.Message):
    if db:
        await db.save_dialog(message.from_user.id, "user", "Смотрит: Кухня и техника")
    
    text = (
        "🍳 <b>Чистка кухни и бытовой техники</b>\n\n"
        "Вернём блеск даже тому, что отмыть уже не надеялись. "
        "Используем деликатные средства, безопасные для любых покрытий.\n\n"
        "<b>Прайс-лист:</b>\n"
        "✅ Духовка изнутри — 1 500 ₽\n"
        "✅ Холодильник (разморозка + мытьё) — 1 200 ₽\n"
        "✅ СВЧ-печь — 500 ₽\n"
        "✅ Вытяжка — 1 000 ₽\n"
        "✅ Варочная панель — 800 ₽\n"
        "✅ Кухонные фасады — от 1 000 ₽\n\n"
        "<b>🔥 Комплекс кухни:</b> вся техника + фасады — 3 500 ₽\n\n"
        "<i>Можно выбрать отдельные позиции или взять комплекс со скидкой.</i>"
    )
    await message.answer(text, parse_mode="HTML")


@router.message(F.text == "🤖 ИИ-расчёт")
async def service_ai_calc(message: types.Message):
    if db:
        await db.save_dialog(message.from_user.id, "user", "Нажал: ИИ-расчёт")
    
    await message.answer(
        "🤖 <b>Умный расчёт стоимости</b>\n\n"
        "Просто опишите задачу своими словами — я пойму.\n\n"
        "<i>Примеры запросов:</i>\n"
        "• <code>Двушка после ремонта, окна грязные, духовку помыть, балкон в хламе</code>\n"
        "• <code>Студия, генеральная уборка, холодильник помыть</code>\n"
        "• <code>Трёшка, поддерживающая, 3 окна, кухня</code>\n\n"
        "Я проанализирую, подберу услуги и рассчитаю цену за пару секунд ⚡\n\n"
        "👇 <i>Опишите задачу одним сообщением.</i>",
        parse_mode="HTML"
    )


# ═══════════════════════════════════════════
# ОБРАБОТЧИК ТЕКСТА ДЛЯ ИИ-КАЛЬКУЛЯТОРА
# ═══════════════════════════════════════════

@router.message(F.text.regexp(r'^[^🔙🧹📅📋💬🏠🧽🔨🪟🍳🤖]'))
async def handle_ai_description(message: types.Message):
    """
    Если пользователь пишет текст, который не совпадает с кнопками меню,
    считаем это описанием для ИИ-калькулятора.
    """
    user_text = message.text.strip()
    
    # Игнорируем слишком короткие сообщения
    if len(user_text) < 10:
        await message.answer(
            "😊 Опишите задачу чуть подробнее (хотя бы 10 символов).\n\n"
            "<i>Например:</i>\n"
            "<code>Двушка, надо помыть окна и духовку</code>",
            parse_mode="HTML"
        )
        return
    
    # Сообщаем пользователю, что начали расчёт
    wait_msg = await message.answer("🤖 Анализирую ваш запрос... Это займёт пару секунд.")
    
    # Отправляем в DeepSeek
    result = await analyze_cleaning_request(user_text)
    
    # Формируем красивый ответ
    services_list = "\n".join([f"  ✅ {s}" for s in result.get("services", [])])
    total_price = result.get("total_price", 0)
    explanation = result.get("explanation", "")
    
    response_text = (
        "🤖 <b>Готово! Вот что я подобрал:</b>\n\n"
        f"<b>Услуги:</b>\n{services_list}\n\n"
        f"<b>💰 Примерная стоимость:</b> {total_price:,} ₽\n\n"
        f"<i>{explanation}</i>\n\n"
        "Чтобы записаться, нажмите <b>📅 Записаться</b> в главном меню."
    )
    
    # Удаляем сообщение "Анализирую..."
    await wait_msg.delete()
    
    # Отправляем результат
    await message.answer(response_text, parse_mode="HTML")
    
    # Сохраняем в БД
    if db:
        await db.save_dialog(message.from_user.id, "user", f"ИИ-запрос: {user_text}")
        await db.save_dialog(message.from_user.id, "assistant", f"ИИ-ответ: {explanation}")


# ═══════════════════════════════════════════
# НАВИГАЦИЯ
# ═══════════════════════════════════════════

@router.message(F.text == "🔙 Главное меню")
async def back_to_main(message: types.Message):
    if db:
        await db.save_dialog(message.from_user.id, "user", "Вернулся в главное меню")
    
    await message.answer(
        "🏠 <b>Вы в главном меню</b>\n\n"
        "Выберите, что хотите сделать:\n"
        "🧹 Изучить услуги\n"
        "📅 Записаться на уборку\n"
        "📋 Посмотреть свои заявки\n"
        "💬 Связаться с нами",
        reply_markup=get_main_keyboard(),
        parse_mode="HTML"
    )


@router.message()
async def echo(message: types.Message):
    """Ловим всё, что не попало в обработчики выше"""
    await message.answer(
        "🤔 Я вас не совсем понял.\n\n"
        "Пожалуйста, воспользуйтесь кнопками меню.\n"
        "Если меню пропало — нажмите /start или 🔙 Главное меню",
        reply_markup=get_main_keyboard()
    )
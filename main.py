import asyncio
import logging
from aiogram import Bot, Dispatcher
from config import BOT_TOKEN
from database import Database
from handlers import start, main_menu, orders, booking, admin

logging.basicConfig(level=logging.INFO)

async def main():
    db = Database()
    await db.create_tables()
    
    start.setup(db)
    main_menu.setup(db)
    orders.setup(db)
    booking.setup(db)
    admin.setup(db)
    
    bot = Bot(token=BOT_TOKEN)
    dp = Dispatcher()
    
    dp.include_router(admin.router)
    dp.include_router(booking.router)
    dp.include_router(start.router)
    dp.include_router(main_menu.router)
    dp.include_router(orders.router)
    
    await bot.delete_webhook(drop_pending_updates=True)
    
    try:
        await dp.start_polling(bot)
    except Exception as e:
        logging.error(f"Ошибка: {e}")
    finally:
        await bot.session.close()

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except (KeyboardInterrupt, SystemExit):
        logging.info("Бот остановлен")
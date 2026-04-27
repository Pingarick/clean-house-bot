import aiosqlite
import logging
from datetime import datetime


class Database:
    def __init__(self, db_path: str = "bot_database.db"):
        self.db_path = db_path
    
    async def create_tables(self):
        """Создаёт все таблицы, если их ещё нет"""
        async with aiosqlite.connect(self.db_path) as db:
            # Таблица пользователей
            await db.execute("""
                CREATE TABLE IF NOT EXISTS users (
                    user_id INTEGER PRIMARY KEY,
                    username TEXT,
                    first_name TEXT,
                    last_name TEXT,
                    phone TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    last_activity TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # Таблица заявок
            await db.execute("""
                CREATE TABLE IF NOT EXISTS orders (
                    order_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER NOT NULL,
                    service_type TEXT,
                    description TEXT,
                    price REAL,
                    order_date DATE,
                    order_time TEXT,
                    status TEXT DEFAULT 'new',
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (user_id) REFERENCES users (user_id)
                )
            """)
            
            # Таблица истории диалогов
            await db.execute("""
                CREATE TABLE IF NOT EXISTS dialog_history (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER NOT NULL,
                    role TEXT NOT NULL,
                    content TEXT NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (user_id) REFERENCES users (user_id)
                )
            """)
            
            # Таблица заблокированных дней
            await db.execute("""
                CREATE TABLE IF NOT EXISTS blocked_days (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    block_date DATE NOT NULL UNIQUE,
                    reason TEXT,
                    blocked_by INTEGER,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            await db.commit()
            logging.info("✅ База данных готова")
    
    # ═══════════ МЕТОДЫ ДЛЯ ПОЛЬЗОВАТЕЛЕЙ ═══════════
    
    async def add_or_update_user(self, user_id: int, username: str = None,
                                  first_name: str = None, last_name: str = None):
        """Добавляет нового пользователя или обновляет существующего"""
        async with aiosqlite.connect(self.db_path) as db:
            cursor = await db.execute("SELECT user_id FROM users WHERE user_id = ?", (user_id,))
            exists = await cursor.fetchone()
            
            if exists:
                await db.execute("""
                    UPDATE users 
                    SET username = ?, first_name = ?, last_name = ?,
                        last_activity = CURRENT_TIMESTAMP
                    WHERE user_id = ?
                """, (username, first_name, last_name, user_id))
            else:
                await db.execute("""
                    INSERT INTO users (user_id, username, first_name, last_name)
                    VALUES (?, ?, ?, ?)
                """, (user_id, username, first_name, last_name))
                logging.info(f"🆕 Новый пользователь: {first_name or user_id}")
            
            await db.commit()
    
    async def get_user(self, user_id: int) -> dict:
        """Получает данные пользователя"""
        async with aiosqlite.connect(self.db_path) as db:
            cursor = await db.execute("SELECT * FROM users WHERE user_id = ?", (user_id,))
            row = await cursor.fetchone()
            
            if row:
                return {
                    "user_id": row[0],
                    "username": row[1],
                    "first_name": row[2],
                    "last_name": row[3],
                    "phone": row[4],
                    "created_at": row[5],
                    "last_activity": row[6]
                }
            return None
    
    # ═══════════ МЕТОДЫ ДЛЯ ЗАЯВОК ═══════════
    
    async def create_order(self, user_id: int, service_type: str = None,
                           description: str = None) -> int:
        """Создаёт новую заявку. Возвращает order_id"""
        async with aiosqlite.connect(self.db_path) as db:
            cursor = await db.execute("""
                INSERT INTO orders (user_id, service_type, description)
                VALUES (?, ?, ?)
            """, (user_id, service_type, description))
            await db.commit()
            return cursor.lastrowid
    
    async def get_user_orders(self, user_id: int) -> list:
        """Получает все заявки пользователя"""
        async with aiosqlite.connect(self.db_path) as db:
            cursor = await db.execute("""
                SELECT * FROM orders 
                WHERE user_id = ? 
                ORDER BY created_at DESC 
                LIMIT 10
            """, (user_id,))
            rows = await cursor.fetchall()
            
            orders = []
            for row in rows:
                orders.append({
                    "order_id": row[0],
                    "service_type": row[2],
                    "description": row[3],
                    "price": row[4],
                    "order_date": row[5],
                    "order_time": row[6],
                    "status": row[7],
                    "created_at": row[8]
                })
            return orders
    
    async def update_order_datetime(self, order_id: int, order_date: str, order_time: str):
        """Обновляет дату и время заявки"""
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute(
                "UPDATE orders SET order_date = ?, order_time = ?, status = 'new' WHERE order_id = ?",
                (order_date, order_time, order_id)
            )
            await db.commit()
    
    async def get_busy_slots(self, order_date: str) -> list:
        """Получает список занятых слотов на указанную дату"""
        async with aiosqlite.connect(self.db_path) as db:
            cursor = await db.execute(
                "SELECT order_time FROM orders WHERE order_date = ? AND status != 'cancelled'",
                (order_date,)
            )
            rows = await cursor.fetchall()
            return [row[0] for row in rows if row[0]]
    
    async def get_all_orders(self) -> list:
        """Получает все заявки (для админки)"""
        async with aiosqlite.connect(self.db_path) as db:
            cursor = await db.execute("""
                SELECT * FROM orders 
                ORDER BY created_at DESC 
                LIMIT 50
            """)
            rows = await cursor.fetchall()
            
            orders = []
            for row in rows:
                orders.append({
                    "order_id": row[0],
                    "user_id": row[1],
                    "service_type": row[2],
                    "description": row[3],
                    "price": row[4],
                    "order_date": row[5],
                    "order_time": row[6],
                    "status": row[7],
                    "created_at": row[8]
                })
            return orders
    
    async def update_order_status(self, order_id: int, status: str):
        """Обновляет статус заявки"""
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute(
                "UPDATE orders SET status = ? WHERE order_id = ?",
                (status, order_id)
            )
            await db.commit()
    
    # ═══════════ МЕТОДЫ ДЛЯ ИСТОРИИ ДИАЛОГОВ ═══════════
    
    async def save_dialog(self, user_id: int, role: str, content: str):
        """Сохраняет сообщение в историю диалога"""
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute("""
                INSERT INTO dialog_history (user_id, role, content)
                VALUES (?, ?, ?)
            """, (user_id, role, content))
            await db.commit()
    
    async def get_dialog_history(self, user_id: int, limit: int = 10) -> list:
        """Получает последние сообщения диалога"""
        async with aiosqlite.connect(self.db_path) as db:
            cursor = await db.execute("""
                SELECT role, content FROM dialog_history
                WHERE user_id = ?
                ORDER BY created_at DESC
                LIMIT ?
            """, (user_id, limit))
            rows = await cursor.fetchall()
            return [{"role": row[0], "content": row[1]} for row in reversed(rows)]
    
    # ═══════════ МЕТОДЫ ДЛЯ БЛОКИРОВКИ ДНЕЙ ═══════════
    
    async def block_day(self, date: str, reason: str = None, admin_id: int = None):
        """Блокирует день для записи"""
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute("""
                INSERT OR IGNORE INTO blocked_days (block_date, reason, blocked_by)
                VALUES (?, ?, ?)
            """, (date, reason, admin_id))
            await db.commit()
    
    async def unblock_day(self, date: str):
        """Разблокирует день"""
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute("DELETE FROM blocked_days WHERE block_date = ?", (date,))
            await db.commit()
    
    async def is_day_blocked(self, date: str) -> bool:
        """Проверяет, заблокирован ли день"""
        async with aiosqlite.connect(self.db_path) as db:
            cursor = await db.execute(
                "SELECT id FROM blocked_days WHERE block_date = ?", (date,)
            )
            row = await cursor.fetchone()
            return row is not None
    
    async def get_blocked_days(self) -> list:
        """Получает список заблокированных дней"""
        async with aiosqlite.connect(self.db_path) as db:
            cursor = await db.execute("SELECT block_date, reason FROM blocked_days")
            rows = await cursor.fetchall()
            return [{"date": row[0], "reason": row[1]} for row in rows]
    
    # ═══════════ СТАТИСТИКА ═══════════
    
    async def get_stats(self) -> dict:
        """Получает общую статистику"""
        async with aiosqlite.connect(self.db_path) as db:
            cursor = await db.execute("SELECT COUNT(*) FROM users")
            total_users = (await cursor.fetchone())[0]
            
            cursor = await db.execute("SELECT COUNT(*) FROM orders")
            total_orders = (await cursor.fetchone())[0]
            
            cursor = await db.execute("SELECT COUNT(*) FROM orders WHERE status = 'new'")
            new_orders = (await cursor.fetchone())[0]
            
            cursor = await db.execute("SELECT COUNT(*) FROM orders WHERE status = 'confirmed'")
            confirmed_orders = (await cursor.fetchone())[0]
            
            cursor = await db.execute("SELECT COUNT(*) FROM orders WHERE status = 'done'")
            done_orders = (await cursor.fetchone())[0]
            
            return {
                "total_users": total_users,
                "total_orders": total_orders,
                "new_orders": new_orders,
                "confirmed_orders": confirmed_orders,
                "done_orders": done_orders
            }
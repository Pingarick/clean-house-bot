# services/deepseek_client.py
import json
import logging
from openai import AsyncOpenAI
from config import DEEPSEEK_API_KEY

# Создаём клиент DeepSeek (он совместим с OpenAI API)
client = AsyncOpenAI(
    api_key=DEEPSEEK_API_KEY,
    base_url="https://api.deepseek.com"  # Важно: URL DeepSeek
)

# Системный промпт — объясняет ИИ его роль
SYSTEM_PROMPT = """
Ты — помощник клининговой компании «Чистый Дом». Твоя задача:
1. Проанализировать описание квартиры и пожелания клиента
2. Подобрать нужные услуги из списка:
   - Поддерживающая уборка (от 1500 руб)
   - Генеральная уборка (от 3500 руб)
   - Уборка после ремонта (от 5000 руб)
   - Мытьё окон (от 500 руб/окно)
   - Чистка кухонной техники (духовка 1500 руб, холодильник 1200 руб, СВЧ 500 руб, вытяжка 1000 руб)
3. Рассчитать примерную стоимость

Отвечай ТОЛЬКО в формате JSON:
{
  "services": ["название услуги 1", "название услуги 2"],
  "total_price": 12345,
  "currency": "RUB",
  "explanation": "краткое пояснение расчёта для клиента, 2-3 предложения"
}
"""

async def analyze_cleaning_request(user_description: str) -> dict:
    """
    Отправляет запрос в DeepSeek и получает структурированный ответ.
    
    Аргументы:
        user_description: текст от клиента, например "двушка после ремонта, окна грязные"
    
    Возвращает:
        dict с ключами services, total_price, explanation
    """
    try:
        logging.info(f"📤 Отправляем запрос в DeepSeek: {user_description[:100]}...")
        
        response = await client.chat.completions.create(
            model="deepseek-chat",  # Быстрая модель для диалогов
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": user_description}
            ],
            temperature=0.7,  # Небольшая креативность
            max_tokens=500,   # Ограничиваем длину ответа
            stream=False      # Ждём полный ответ
        )
        
        # Получаем текст ответа
        answer_text = response.choices[0].message.content
        logging.info(f"📥 Ответ DeepSeek: {answer_text[:100]}...")
        
        # Парсим JSON из ответа
        # Иногда DeepSeek оборачивает JSON в ```json...``` — убираем
        if "```json" in answer_text:
            answer_text = answer_text.split("```json")[1].split("```")[0]
        elif "```" in answer_text:
            answer_text = answer_text.split("```")[1].split("```")[0]
        
        result = json.loads(answer_text.strip())
        return result
        
    except json.JSONDecodeError as e:
        logging.error(f"❌ Ошибка парсинга JSON: {e}")
        return {
            "services": [],
            "total_price": 0,
            "currency": "RUB",
            "explanation": "Не удалось рассчитать стоимость. Пожалуйста, опишите задачу подробнее."
        }
    except Exception as e:
        logging.error(f"❌ Ошибка DeepSeek API: {e}")
        return {
            "services": [],
            "total_price": 0,
            "currency": "RUB",
            "explanation": "Сервис временно недоступен. Попробуйте позже или свяжитесь с оператором."
        }
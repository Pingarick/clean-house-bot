import os
from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN")
ADMIN_IDS = [int(id) for id in os.getenv("ADMIN_IDS", "").split(",") if id]
DEEPSEEK_API_KEY = os.getenv("DEEPSEEK_API_KEY")

BASE_PRICES = {
    "стандарт": 1500,
    "генеральная": 3500,
    "после ремонта": 5000
}
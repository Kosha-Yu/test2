import os

from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN")
DB_NAME = os.getenv("DB_NAME", "tasks.db")

if not BOT_TOKEN:
    raise RuntimeError("Не задан BOT_TOKEN. Создайте файл .env со строкой BOT_TOKEN=ваш_токен")

import asyncio
import logging

from aiogram import Bot, Dispatcher
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.types import BotCommand

import config
from db.database import init_db
from src.handlers import router


async def main() -> None:
    logging.basicConfig(level=logging.INFO)
    init_db()

    bot = Bot(token=config.BOT_TOKEN)
    dp = Dispatcher(storage=MemoryStorage())
    dp.include_router(router)

    await bot.set_my_commands([
        BotCommand(command="start", description="Запуск и регистрация"),
        BotCommand(command="add", description="Добавить задачу"),
        BotCommand(command="tasks", description="Мои задачи"),
        BotCommand(command="done", description="Отметить выполненной"),
        BotCommand(command="delete", description="Удалить задачу"),
        BotCommand(command="stats", description="Статистика"),
        BotCommand(command="cancel", description="Отменить действие"),
    ])

    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())

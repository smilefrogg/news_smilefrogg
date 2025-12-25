import asyncio
import logging
from aiogram import Bot, Dispatcher
from config import TELEGRAM_TOKEN, DATABASE_PATH
from app.db import sheet
from app.handlers import start as start_h
from app.handlers import interests as interests_h
from app.handlers import news as news_h
from app.services import scheduler as sched_service


logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


async def main():
    logger.info("Initializing database...")
    sheet.init_db(DATABASE_PATH)

    bot = Bot(token=TELEGRAM_TOKEN, parse_mode="HTML")
    dp = Dispatcher()

    start_h.register_handlers(dp)
    interests_h.register_handlers(dp)
    news_h.register_handlers(dp)

    sched_service.start_scheduler(dp, bot)

    logger.info("✅ Бот запущен и слушает обновления...")
    await dp.start_polling(bot)


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except (KeyboardInterrupt, SystemExit):
        logger.warning("Бот остановлен вручную.")

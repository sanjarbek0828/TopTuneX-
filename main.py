import asyncio
from aiogram import Bot, Dispatcher
from aiogram.fsm.storage.memory import MemoryStorage
from config import settings, setup_cookies
from handlers import message_handlers, callback_handlers, upload_handlers, admin_handlers
from middlewares.user_middleware import UserTrackingMiddleware
from utils.logging_config import setup_logging, get_logger

setup_logging()
logger = get_logger(__name__)


async def main():
    if settings.BOT_TOKEN == "YOUR_BOT_TOKEN_HERE":
        logger.error("BOT_TOKEN o'rnatilmagan. .env faylini tekshiring.")
        return

    cookies = setup_cookies()
    if cookies:
        logger.warning("Cookies yuklandi.")
    else:
        logger.warning(
            "Cookies topilmadi. YouTube/Instagram yuklashlari bloklanishi mumkin."
        )

    if not settings.admin_id_list:
        logger.warning("ADMIN_IDS o'rnatilmagan.")

    bot = Bot(token=settings.BOT_TOKEN)
    dp = Dispatcher(storage=MemoryStorage())

    dp.message.middleware(UserTrackingMiddleware())
    dp.callback_query.middleware(UserTrackingMiddleware())

    dp.include_router(admin_handlers.router)
    dp.include_router(upload_handlers.router)
    dp.include_router(message_handlers.router)
    dp.include_router(callback_handlers.router)

    logger.warning("Bot ishga tushmoqda...")
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())

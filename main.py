from aiogram import Bot, Dispatcher, types
from aiogram.client.session.aiohttp import AiohttpSession
import asyncio
import os
import logging
from dotenv import load_dotenv
from handlers import router

load_dotenv()

async def main():
    
    logging.basicConfig(level=logging.INFO)
    proxy_url = os.getenv("PROXY_URL")
    session = AiohttpSession(proxy=proxy_url) 
    bot_token = os.getenv("TOKEN")
    bot = Bot(token=bot_token, session=session)
    dp = Dispatcher()
    dp.include_router(router)
    await dp.start_polling(bot)

if __name__ == "__main__": 
    asyncio.run(main())

    
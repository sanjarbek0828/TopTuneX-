import asyncio
from services.media_service import media_service

async def main():
    res = await media_service.scrape_pinterest('https://pin.it/16ZPRfeWS', 'test_123')
    print("RESULT:", res)

if __name__ == '__main__':
    asyncio.run(main())

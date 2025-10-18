import os, sys, asyncio, logging
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path: sys.path.insert(0, ROOT)
from app.tg_client import ensure_ready, bot
logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)s | %(message)s")
asyncio.run(ensure_ready())
print("HEALTHCHECK_OK")
asyncio.get_event_loop().run_until_complete(bot.session.close())

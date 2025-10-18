import os, asyncio, logging, re
from aiogram import Bot, Dispatcher, F
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.client.session.aiohttp import AiohttpSession
from aiogram.client.telegram import TelegramAPIServer
from aiogram.types import CallbackQuery
from aiogram.exceptions import TelegramRetryAfter, TelegramNetworkError

from .config import Config
from .inline import kb_for_post
from .analytics.db import init_db, insert_post, post_exists, add_click, ctr_stats
from .utils import enqueue_post

CFG=Config()

BOT_LOG = "bot.log"
NETWORK_LOG = "network.log"
logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)s | %(message)s")

def _auto_proxy_from_env_or_windows(default_proxy: str | None) -> str | None:
    if default_proxy: return default_proxy or None
    for key in ("HTTPS_PROXY","https_proxy","HTTP_PROXY","http_proxy"):
        if os.environ.get(key): return os.environ.get(key)
    try:
        import winreg
        reg = winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\Microsoft\Windows\CurrentVersion\Internet Settings")
        enable, _ = winreg.QueryValueEx(reg, "ProxyEnable")
        if int(enable) == 1:
            server, _ = winreg.QueryValueEx(reg, "ProxyServer")
            if "=" in server:
                parts = dict(s.split("=",1) for s in server.split(";") if "=" in s)
                hostport = parts.get("https") or parts.get("http")
            else:
                hostport = server
            if hostport:
                return "http://" + hostport if "://" not in hostport else hostport
    except Exception: pass
    return None

def _sanitize_api_base(raw: str | None) -> str:
    base = (raw or "").strip()
    if not base: return "https://api.telegram.org"
    base = re.sub(r"/+$", "", base)
    base = re.sub(r"/(bot|api)$", "", base, flags=re.IGNORECASE)
    return base or "https://api.telegram.org"

api_server = TelegramAPIServer.from_base(_sanitize_api_base(CFG.BOT_API_BASE))
session=AiohttpSession(
    timeout=CFG.REQUEST_TIMEOUT,
    proxy=_auto_proxy_from_env_or_windows(CFG.PROXY_URL or None),
    api=api_server
)
bot=Bot(CFG.BOT_TOKEN, default=DefaultBotProperties(parse_mode=ParseMode.HTML), session=session)
dp=Dispatcher()

async def ensure_ready():
    if not CFG.BOT_TOKEN or CFG.BOT_TOKEN.strip()=="":
        raise RuntimeError("BOT_TOKEN пуст. Заполни .env (BOT_TOKEN=...)")
    if not CFG.CHANNEL_ID:
        raise RuntimeError("CHANNEL_ID пуст. Заполни .env (CHANNEL_ID=-100...)")
    init_db()
    open(NETWORK_LOG,"a",encoding="utf-8").write(f"API base: {api_server.api_url}\n")
    last_err=None
    for i in range(1, CFG.RETRY_ATTEMPTS+1):
        try:
            me = await bot.get_me()
            logging.info(f"✅ Бот онлайн: @{me.username} (id={me.id})")
            return
        except TelegramNetworkError as e:
            last_err=e; open(NETWORK_LOG,"a",encoding="utf-8").write(f"[retry {i}] TelegramNetworkError: {e}\n"); await asyncio.sleep(2)
        except Exception as e:
            last_err=e; open(NETWORK_LOG,"a",encoding="utf-8").write(f"[retry {i}] Exception: {e}\n"); await asyncio.sleep(2)
    raise RuntimeError(f"Не удалось подключиться к Bot API. Последняя ошибка: {last_err}")

async def _send_with_retry(**kwargs):
    max_retries, delay = CFG.RETRY_ATTEMPTS, 1
    for attempt in range(1, max_retries + 1):
        try:
            return await bot.send_message(**kwargs)
        except TelegramRetryAfter as e:
            open(NETWORK_LOG,"a",encoding="utf-8").write(f"FloodWait {e.retry_after}s (attempt {attempt})\n"); await asyncio.sleep(e.retry_after + 1)
        except TelegramNetworkError as e:
            open(NETWORK_LOG,"a",encoding="utf-8").write(f"Network error: {e} (attempt {attempt})\n"); await asyncio.sleep(delay); delay=min(delay*2,30)
        except Exception as e:
            open(NETWORK_LOG,"a",encoding="utf-8").write(f"Send error: {e} (attempt {attempt})\n"); await asyncio.sleep(delay); delay=min(delay*2,30)
    raise RuntimeError("Не удалось отправить сообщение после повторов.")

async def post_draft(draft):
    if post_exists(draft.post_hash):
        logging.info("⏭ Пропуск дубликата: %s", draft.title); return None
    insert_post(draft.post_hash, draft.title, draft.url)
    msg_kwargs=dict(chat_id=CFG.CHANNEL_ID,text=draft.rendered,disable_web_page_preview=CFG.DISABLE_WEB_PAGE_PREVIEW,reply_markup=kb_for_post(draft.post_hash, include_more=True))
    try:
        return await _send_with_retry(**msg_kwargs)
    except Exception as e:
        enqueue_post({"chat_id":CFG.CHANNEL_ID,"text":draft.rendered,"disable_web_page_preview":CFG.DISABLE_WEB_PAGE_PREVIEW,"post_hash":draft.post_hash})
        open(BOT_LOG,"a",encoding="utf-8").write(f"[queued] {draft.post_hash}: {e}\n"); return None

@dp.callback_query(F.data.startswith(("more:", "like:", "dislike:")))
async def on_cb(query: CallbackQuery):
    try: action, post_hash=query.data.split(":",1)
    except Exception: await query.answer("Ошибка данных", show_alert=False); return
    add_click(post_hash, action, query.from_user.id)
    if action=="more": await query.answer("Смотри источник в тексте поста 👆", show_alert=False)
    else:
        stats=ctr_stats(post_hash); await query.answer(f"👍{stats['like']} 👎{stats['dislike']} • Подробнее: {stats['more']}", show_alert=False)

import random, asyncio, logging, datetime, zoneinfo
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.date import DateTrigger
from apscheduler.triggers.cron import CronTrigger
from .config import Config
from .content.sources import parse_feeds, try_extract_image
from .content.generators import make_basic_draft, Draft
from .content.renderer import render_html
from .tg_client import ensure_ready, post_draft, bot
from .utils import detect_category, impact_score, append_utm, drain_queue
CFG=Config()
async def _prepare_draft(item:dict)->Draft:
    d=make_basic_draft(item, CFG.LONG_THRESHOLD)
    d.url=append_utm(d.url, CFG.APPEND_UTM, CFG.UTM_SOURCE, CFG.UTM_MEDIUM, CFG.UTM_CAMPAIGN)
    cat,emoji=detect_category(f"{d.title} {d.summary}", CFG.CATEGORY_RULES_FILE); d.category,d.category_emoji=cat,emoji
    d.impact_score=impact_score(d.title, d.summary)
    if d.is_long:
        try: img=await try_extract_image(d.url)
        except Exception: img=None
        d.image_url=img or None
    d.rendered=render_html(d); return d
def _today_slots(tz:str)->list[datetime.datetime]:
    z=zoneinfo.ZoneInfo(tz); now=datetime.datetime.now(z)
    start_h=CFG.POST_HOURS_START; end_h=CFG.POST_HOURS_END; n_posts=random.randint(CFG.DAILY_MIN_POSTS, CFG.DAILY_MAX_POSTS)
    candidates=[now.replace(hour=h,minute=m,second=0,microsecond=0) for h in range(start_h,end_h+1) for m in (0,10,20,30,40,50)]
    candidates=[dt for dt in candidates if dt>now]
    if len(candidates)<=n_posts: return candidates
    return sorted(random.sample(candidates, n_posts))
async def schedule_today(sched:AsyncIOScheduler):
    slots=_today_slots(CFG.TZ); logging.info(f"🗓 План постинга на сегодня: {len(slots)} слотов")
    for dt in slots: sched.add_job(job_post_once, trigger=DateTrigger(run_date=dt))
async def job_post_once():
    try:
        with open(CFG.FEEDS_FILE,"r",encoding="utf-8") as f: feed_urls=[line.strip() for line in f if line.strip() and not line.startswith("#")]
    except Exception: feed_urls=[]
    if not feed_urls: logging.warning("Нет источников в feeds.txt"); return
    items=list(parse_feeds(feed_urls, limit_per_feed=6)); random.shuffle(items)
    if not items: logging.warning("Пустая выборка из RSS"); return
    for item in items:
        d=await _prepare_draft(item)
        if d.impact_score is not None and d.impact_score<CFG.IMPACT_MIN_SCORE: continue
        await post_draft(d); break
async def post_digest(kind:str):
    import sqlite3
    from .analytics.db import DB_PATH, ctr_stats
    from .tg_client import bot
    z=zoneinfo.ZoneInfo(CFG.TZ); now=datetime.datetime.now(z); date_str=now.strftime("%Y-%m-%d")
    conn=sqlite3.connect(DB_PATH); cur=conn.cursor()
    cur.execute("SELECT hash, title, url, created_at FROM posts WHERE date(created_at)=? ORDER BY id DESC",(date_str,)); rows=cur.fetchall(); conn.close()
    scored=[]; 
    for h,title,url,ts in rows:
        stats=ctr_stats(h); score=stats.get("more",0)+stats.get("like",0)*2-stats.get("dislike",0); scored.append((score,title,url))
    scored.sort(reverse=True); top=scored[:CFG.DIGEST_TOP_N]
    if not top: return
    title="🌅 Утренний дайджест" if kind=="morning" else "🌇 Вечерний дайджест"
    lines=[f"<b>{title}</b>"]
    for i,(s,t,u) in enumerate(top, start=1): lines.append(f"{i}. {escape_html(t)} — <a href='{u}'>ссылка</a>  (рейтинг {s})")
    text="\n".join(lines); await bot.send_message(chat_id=CFG.CHANNEL_ID, text=text, disable_web_page_preview=True)
def escape_html(t:str)->str: return t.replace("&","&amp;").replace("<","&lt;").replace(">","&gt;")
async def main():
    try: await ensure_ready()
    except Exception as e: logging.warning(f"Стартуем в оффлайн-режиме: {e}")
    def _noop(_): pass
    drain_queue(_noop)
    sched=AsyncIOScheduler(timezone=CFG.TZ); await schedule_today(sched)
    sched.add_job(lambda: asyncio.create_task(schedule_today(sched)), CronTrigger(hour=0, minute=1))
    sched.add_job(lambda: asyncio.create_task(post_digest("morning")), CronTrigger(hour=CFG.MORNING_DIGEST_HOUR, minute=0))
    sched.add_job(lambda: asyncio.create_task(post_digest("evening")), CronTrigger(hour=CFG.EVENING_DIGEST_HOUR, minute=0))
    sched.start()
    while True: await asyncio.sleep(3600)

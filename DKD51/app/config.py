import os
from dotenv import load_dotenv
load_dotenv()
class Config:
    BOT_TOKEN = os.getenv("BOT_TOKEN")
    CHANNEL_ID = int(os.getenv("CHANNEL_ID", "0"))
    TZ = os.getenv("TZ", "Europe/Amsterdam")
    POST_HOURS_START = int(os.getenv("POST_HOURS_START", "8"))
    POST_HOURS_END = int(os.getenv("POST_HOURS_END", "23"))
    DAILY_MIN_POSTS = int(os.getenv("DAILY_MIN_POSTS", "5"))
    DAILY_MAX_POSTS = int(os.getenv("DAILY_MAX_POSTS", "11"))
    FEEDS_FILE = os.getenv("FEEDS_FILE", "feeds.txt")
    DISABLE_WEB_PAGE_PREVIEW = os.getenv("DISABLE_WEB_PREVIEW", "true").lower() == "true"
    VISUALS_ONLY_FOR_LONG = os.getenv("VISUALS_ONLY_FOR_LONG", "true").lower() == "true"
    LONG_THRESHOLD = int(os.getenv("LONG_THRESHOLD", "550"))
    IMPACT_MIN_SCORE = int(os.getenv("IMPACT_MIN_SCORE", "6"))
    CATEGORY_RULES_FILE = os.getenv("CATEGORY_RULES_FILE", "categories.json")
    KEYWORD_LINKS_FILE = os.getenv("KEYWORD_LINKS_FILE", "keyword_links.json")
    MORNING_DIGEST_HOUR = int(os.getenv("MORNING_DIGEST_HOUR", "9"))
    EVENING_DIGEST_HOUR = int(os.getenv("EVENING_DIGEST_HOUR", "21"))
    DIGEST_TOP_N = int(os.getenv("DIGEST_TOP_N", "8"))
    APPEND_UTM = os.getenv("APPEND_UTM", "true").lower() == "true"
    UTM_SOURCE = os.getenv("UTM_SOURCE", "telegram")
    UTM_MEDIUM = os.getenv("UTM_MEDIUM", "channel")
    UTM_CAMPAIGN = os.getenv("UTM_CAMPAIGN", "dkd")
    TICKER_REGEX = os.getenv("TICKER_REGEX", r"\b[A-Z]{2,6}\b")
    REQUEST_TIMEOUT = int(os.getenv("REQUEST_TIMEOUT", "30"))
    RETRY_ATTEMPTS = int(os.getenv("RETRY_ATTEMPTS", "8"))
    PROXY_URL = os.getenv("PROXY_URL", "").strip()
    BOT_API_BASE = os.getenv("BOT_API_BASE", "").strip()

import feedparser, hashlib, httpx
from bs4 import BeautifulSoup
async def fetch_html(url:str)->str:
    try:
        async with httpx.AsyncClient(timeout=15) as client:
            r=await client.get(url, follow_redirects=True)
            if r.status_code==200: return r.text
    except Exception: return ""
    return ""
def parse_feeds(feed_urls:list, limit_per_feed:int=10):
    for feed in feed_urls:
        try:
            fp=feedparser.parse(feed)
            for e in fp.entries[:limit_per_feed]:
                title=getattr(e,"title","").strip()
                link=getattr(e,"link","").strip()
                summary=getattr(e,"summary","").strip()
                if not title or not link: continue
                h=hashlib.sha256((title+'|'+link).encode('utf-8')).hexdigest()[:16]
                yield {"title":title,"url":link,"summary":summary,"hash":h}
        except Exception: continue
async def try_extract_image(url:str)->str:
    html=await fetch_html(url)
    if not html: return ""
    soup=BeautifulSoup(html,"lxml")
    og=soup.find("meta",property="og:image")
    if og and og.get("content"): return og["content"]
    return ""

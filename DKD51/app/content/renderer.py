from .generators import Draft
from ..config import Config
from ..utils import apply_keyword_links, highlight_tickers
CFG=Config()
def render_html(d:Draft)->str:
    title=d.title
    if d.category_emoji: title=f"{d.category_emoji} {title}"
    if d.impact_score is not None: title=f"{title}  •  <b>{d.impact_score}/10</b>"
    body=f"<b>{escape_html(title)}</b>"
    if d.is_long and d.summary: body+="\n\n"+escape_html(d.summary)
    body=apply_keyword_links(body, CFG.KEYWORD_LINKS_FILE)
    body=highlight_tickers(body, CFG.TICKER_REGEX)
    body+=f"\n\n<a href='{d.url}'>Источник</a>"
    return body
def escape_html(t:str)->str: return t.replace("&","&amp;").replace("<","&lt;").replace(">","&gt;")

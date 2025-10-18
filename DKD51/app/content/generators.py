from dataclasses import dataclass
@dataclass
class Draft:
    title:str; url:str; summary:str; is_long:bool; image_url:str|None; post_hash:str
    rendered:str|None=None; impact_score:int|None=None; category:str|None=None; category_emoji:str|None=None
AI_TONE_PREFIXES=["🔥 Главное за день: ","⚡ Точка внимания: ","📊 Фокус рынка: ","💡 Инсайт: "]
def ai_tone_title(title:str)->str:
    prefix=AI_TONE_PREFIXES[hash(title)%len(AI_TONE_PREFIXES)]; return f"{prefix}{title}"
def make_basic_draft(item:dict,long_threshold:int)->Draft:
    title=item["title"]; url=item["url"]; summary=item.get("summary",""); is_long=len(summary)>=long_threshold
    return Draft(title=ai_tone_title(title),url=url,summary=summary,is_long=is_long,image_url=None if not is_long else None,post_hash=item["hash"])

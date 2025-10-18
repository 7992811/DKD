import os, re, json, datetime
QUEUE_FILE = "queue.jsonl"
def load_json_file(path:str, default:dict)->dict:
    try:
        with open(path,"r",encoding="utf-8") as f: return json.load(f)
    except Exception: return default
def detect_category(text:str, cfg_path:str):
    rules=load_json_file(cfg_path,{}); txt=text.lower()
    for cat,meta in rules.items():
        for kw in meta.get("keywords",[]):
            if kw in txt: return cat, meta.get("emoji","")
    return "",""
def impact_score(title:str, summary:str)->int:
    txt=f"{title} {summary}".lower(); score=1
    for kw in ["crash","обвал","рекорд","санкц","default","дефолт","ставка","inflation","инфляц","halt","делистинг","банкрот","дивиденды","buyback","guidance","warning","офз","yield","доходност"]:
        if kw in txt: score+=1
    score+=min(len(summary)//200,3); return max(1,min(10,score))
def apply_keyword_links(text:str, mapping_path:str)->str:
    mapping=load_json_file(mapping_path,{})
    for key,url in mapping.items():
        pattern=re.escape(key); text=re.sub(rf"\b({pattern})\b", rf"<a href='{url}'>\1</a>", text, count=1)
    return text
def append_utm(url:str, enable:bool, src:str, med:str, camp:str)->str:
    if not enable or "utm_" in url: return url
    sep="&" if "?" in url else "?"; return f"{url}{sep}utm_source={src}&utm_medium={med}&utm_campaign={camp}"
def highlight_tickers(text:str, ticker_regex:str)->str:
    try: rx=re.compile(ticker_regex)
    except Exception: rx=re.compile(r"\b[A-Z]{2,6}\b")
    return rx.sub(lambda m: f"<code>{m.group(0)}</code>", text)
def enqueue_post(draft_dict: dict):
    try:
        with open(QUEUE_FILE, "a", encoding="utf-8") as f:
            f.write(json.dumps({**draft_dict, "_queued_at": datetime.datetime.utcnow().isoformat()+"Z"}, ensure_ascii=False) + "\n")
    except Exception: pass
def drain_queue(post_func):
    if not os.path.exists(QUEUE_FILE): return
    try:
        with open(QUEUE_FILE, "r", encoding="utf-8") as f:
            lines = f.readlines()
    except Exception: return
    if not lines: return
    remaining = []
    for line in lines:
        try:
            data = json.loads(line); post_func(data)
        except Exception:
            remaining.append(line)
    try:
        if remaining:
            with open(QUEUE_FILE, "w", encoding="utf-8") as f: f.writelines(remaining)
        else:
            os.remove(QUEUE_FILE)
    except Exception: pass

import os, sys, subprocess, datetime
def log(line):
    with open("setup.log","a",encoding="utf-8") as f:
        f.write(f"{datetime.datetime.utcnow().isoformat()}Z | {line}\n")
    print(line)
def write_env(token:str, chat_id:str):
    lines=[]
    with open(".env.example","r",encoding="utf-8") as f:
        for ln in f:
            if ln.startswith("BOT_TOKEN="): lines.append(f"BOT_TOKEN={token}\n")
            elif ln.startswith("CHANNEL_ID="): lines.append(f"CHANNEL_ID={chat_id}\n")
            else: lines.append(ln)
    with open(".env","w",encoding="utf-8") as f: f.writelines(lines)
def run(cmd:list):
    log(f"$ {' '.join(cmd)}"); return subprocess.call(cmd)
def main():
    log("=== DKD Enterprise Setup V4.1 ===")
    token=input("BOT_TOKEN: ").strip()
    chat=input("CHANNEL_ID (-100...): ").strip()
    if not token or not chat.startswith("-100"): log("ERR: Неверные BOT_TOKEN/CHANNEL_ID"); sys.exit(2)
    write_env(token, chat); log("OK: .env создан")
    run([sys.executable,"-m","pip","install","--upgrade","pip"])
    if run([sys.executable,"-m","pip","install","-r","requirements.txt"])!=0: log("ERR: Не удалось установить зависимости"); sys.exit(5)
    if run([sys.executable,"tools/healthcheck.py"])!=0: log("ERR: Проверка не пройдена (см. network.log)"); sys.exit(3)
    if run([sys.executable,"main.py"])!=0: log("ERR: Не удалось отправить тестовый пост. Убедись, что бот — админ канала."); sys.exit(4)
    log("OK: Тестовый пост отправлен. Запускаю планировщик..."); run([sys.executable,"run_scheduler.py"])
if __name__=="__main__": main()

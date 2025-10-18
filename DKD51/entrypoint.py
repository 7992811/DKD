# entrypoint.py — автостартер для Render / Railway / Docker
import os, subprocess, sys, datetime

def write_env_from_render():
    """Создаёт .env из переменных окружения Render / Railway"""
    bot = os.environ.get("BOT_TOKEN", "")
    chat = os.environ.get("CHANNEL_ID", "")
    if not bot or not chat.startswith("-100"):
        print("[FATAL] Не заданы BOT_TOKEN или CHANNEL_ID (-100...)", flush=True)
        sys.exit(2)

    # читаем .env.example, заменяем только нужные строки
    lines = []
    with open(".env.example", "r", encoding="utf-8") as f:
        for ln in f:
            if ln.startswith("BOT_TOKEN="):
                lines.append(f"BOT_TOKEN={bot}\n")
            elif ln.startswith("CHANNEL_ID="):
                lines.append(f"CHANNEL_ID={chat}\n")
            else:
                lines.append(ln)

    # гарантируем правильный базовый адрес API
    ok = False
    for i, ln in enumerate(lines):
        if ln.startswith("BOT_API_BASE="):
            lines[i] = "BOT_API_BASE=https://api.telegram.org\n"
            ok = True
            break
    if not ok:
        lines.append("BOT_API_BASE=https://api.telegram.org\n")

    # если задан PROXY_URL — добавляем его
    proxy = os.environ.get("PROXY_URL", "")
    if proxy:
        for i, ln in enumerate(lines):
            if ln.startswith("PROXY_URL="):
                lines[i] = f"PROXY_URL={proxy}\n"
                break

    with open(".env", "w", encoding="utf-8") as f:
        f.writelines(lines)
    print("[OK] .env создан из переменных окружения Render/Railway", flush=True)


def run(cmd):
    print("$ " + " ".join(cmd), flush=True)
    rc = subprocess.call(cmd)
    if rc != 0:
        print(f"[FATAL] Команда завершилась с ошибкой: {cmd}", flush=True)
        sys.exit(rc)


if __name__ == "__main__":
    print("=== DKD cloud start ===", datetime.datetime.utcnow().isoformat() + "Z", flush=True)
    write_env_from_render()

    # Проверка токена и подключения
    run([sys.executable, "tools/healthcheck.py"])

    # Запуск планировщика постинга
    run([sys.executable, "run_scheduler.py"])

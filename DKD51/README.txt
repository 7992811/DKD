DKD — Enterprise Edition V4.1
- Автосеть: PROXY_URL → HTTPS_PROXY/HTTP_PROXY → Windows Proxy.
- BOT_API_BASE автоматически = https://api.telegram.org, если .env пуст/неверен.
- Санитизация базового URL (уберёт /bot, /api, конечный /).
- Логи: setup.log, network.log, bot.log.
- Оффлайн-очередь: queue.jsonl.
Запуск: переименуй SETUP_WINDOWS.txt → SETUP_WINDOWS.bat и запусти.

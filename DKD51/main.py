import asyncio, logging
from app.tg_client import ensure_ready, post_draft
from app.content.generators import Draft
from app.content.renderer import render_html
async def main():
    await ensure_ready()
    draft=Draft(title="Тестовый пост DKD V4.1: проверка подключения", url="https://example.com",
                summary="Длинное описание для проверки форматирования. Если видишь этот текст в канале — всё ок.",
                is_long=True, image_url=None, post_hash="test-post-hash", rendered=None)
    draft.rendered=render_html(draft); await post_draft(draft)
if __name__=="__main__":
    logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)s | %(message)s")
    asyncio.run(main())

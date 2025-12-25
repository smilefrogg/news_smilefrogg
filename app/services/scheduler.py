from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger
import pytz
from app.db import crud
from app.services.parcer import fetch_news_for_interest
import asyncio

MOSCOW = pytz.timezone("Europe/Moscow")

def start_scheduler(dp, bot):
    scheduler = BackgroundScheduler(timezone=MOSCOW)
    times = [(8, 0), (12, 0), (19, 00)]
    for h, m in times:
        trigger = CronTrigger(hour=h, minute=m)
        scheduler.add_job(
            send_all_news_job,
            trigger,
            args=(bot,),
            id=f"news_{h}_{m}",
            replace_existing=True,
        )
    scheduler.start()

def send_all_news_job(bot):
    loop = asyncio.new_event_loop()
    try:
        asyncio.set_event_loop(loop)
        loop.run_until_complete(_send_all_news(bot))
    finally:
        loop.close()

async def _send_all_news(bot):
    rows = crud.get_users_with_interests()
    for tg_id, interests_str in rows:
        if not interests_str:
            continue

        interests = interests_str.split(",")
        try:
            await bot.send_message(tg_id, "🔔 Время новостей по вашим интересам! Сбор...")
        except Exception:
            continue

        for interest in interests:
            items = await fetch_news_for_interest(interest, limit=3)
            if not items:
                try:
                    await bot.send_message(tg_id, f'По теме "{interest}" новостей не найдено.')
                except Exception:
                    pass
                continue

            text = f"📌 {interest} — топ {len(items)}\n\n"
            for it in items:
                text += f'• {it["title"]}\n'

            try:
                await bot.send_message(
                    tg_id,
                    text,
                    parse_mode="HTML",
                    disable_web_page_preview=True,
                )
            except Exception:
                pass

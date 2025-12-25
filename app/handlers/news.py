from aiogram import Router, types
from app.db import crud
from app.services.parcer import fetch_news_for_interest

router = Router()

@router.message(lambda m: m.text and m.text.lower() == 'получить новости сейчас')
async def cmd_send_news_now(message: types.Message):
    user = crud.get_user_by_tg(message.from_user.id)
    if not user:
        await message.answer('Сначала /start')
        return

    uid = user[0]
    interests = crud.get_user_interests(uid)
    if not interests:
        await message.answer('У тебя нет интересов. Выбери их через "Выбрать интересы".')
        return

    await message.answer('🕐 Собираю новости... Это может занять пару секунд.')

    for (_id, name) in interests:
        items = await fetch_news_for_interest(name, limit=3)

        if not items:
            await message.answer(f'По теме «{name}» новостей не найдено.')
            continue

        text = f'📌 {name} — топ {len(items)} новостей:\n\n'
        for it in items:
            text += f'• <a href="{it["url"]}">{it["title"]}</a>\n'

        await message.answer(text, parse_mode='HTML', disable_web_page_preview=False)


def register_handlers(dp):
    dp.include_router(router)
    
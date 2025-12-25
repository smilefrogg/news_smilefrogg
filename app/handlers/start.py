from aiogram import Router, types
from aiogram.filters import Command
from app.db import crud
from app.keyboards.menu import main_menu

router = Router()

@router.message(Command("start"))
async def cmd_start(message: types.Message):
    user = message.from_user
    crud.create_or_get_user(user.id, user.first_name, user.username)
    text = (
        f"Привет, {user.first_name}! Я бот, который шлёт новости по интересам.\n"
        "Выбери интересы через меню — «Выбрать интересы»."
    )
    await message.answer(text, reply_markup=main_menu())


@router.message()
async def handle_menu_text(message: types.Message):
    text = message.text.strip().lower()

    if text == 'выбрать интересы':
        from app.handlers.interests import cmd_choose_interests
        await cmd_choose_interests(message)

    elif text == 'мои интересы':
        user = crud.get_user_by_tg(message.from_user.id)
        if not user:
            await message.answer('Сначала /start')
            return
        uid = user[0]
        ints = crud.get_user_interests(uid)
        if not ints:
            await message.answer('У тебя пока нет интересов. Нажми "Выбрать интересы".')
        else:
            await message.answer('Твои интересы: ' + ', '.join([n for (_, n) in ints]))

    elif text == 'получить новости сейчас':
        from app.handlers.news import cmd_send_news_now
        await cmd_send_news_now(message)

    elif text == 'отписаться':
        u = crud.get_user_by_tg(message.from_user.id)
        if not u:
            await message.answer('Сначала /start')
            return
        uid = u[0]
        import sqlite3
        from config import DATABASE_PATH
        conn = sqlite3.connect(DATABASE_PATH)
        cur = conn.cursor()
        cur.execute('DELETE FROM users WHERE id = ?', (uid,))
        conn.commit()
        conn.close()
        await message.answer('Ты отписан. Чтобы начать заново — /start')

    else:
        await message.answer('Не понимаю. Используй кнопки меню.', reply_markup=main_menu())


def register_handlers(dp):
    dp.include_router(router)

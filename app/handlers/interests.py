from aiogram import Router, types
from app.db import crud
from app.keyboards.menu import build_interests_inline

router = Router()


@router.message(lambda m: m.text and m.text.lower() == 'выбрать интересы')
async def cmd_choose_interests(message: types.Message):
    user = crud.get_user_by_tg(message.from_user.id)
    if not user:
        crud.create_or_get_user(message.from_user.id, message.from_user.first_name, message.from_user.username)
        user = crud.get_user_by_tg(message.from_user.id)

    uid = user[0]
    all_ints = crud.list_all_interests()
    chosen = crud.get_user_interests(uid)
    chosen_ids = {i for (i, _) in chosen}
    available = [(i, n) for (i, n) in all_ints if i not in chosen_ids]

    if not available:
        await message.answer('Ты уже выбрал все интересы (или осталось меньше).', reply_markup=types.ReplyKeyboardRemove())
        return

    kb = build_interests_inline(available)
    await message.answer(
        'Выбери интерес (макс 3). Нажимай, пока не выберешь — в конце нажми "Это всё".',
        reply_markup=kb
    )


@router.callback_query(lambda c: c.data and c.data.startswith('interest:'))
async def cb_interest_handler(call: types.CallbackQuery):
    data = call.data.split(':', 1)[1]
    user = crud.get_user_by_tg(call.from_user.id)
    if not user:
        crud.create_or_get_user(call.from_user.id, call.from_user.first_name, call.from_user.username)
        user = crud.get_user_by_tg(call.from_user.id)

    uid = user[0]

    if data == 'done':
        ints = crud.get_user_interests(uid)
        if not ints:
            await call.answer('Ты ничего не выбрал.', show_alert=True)
            await call.message.answer('Ты не выбрал ни одного интереса. Повтори выбор.')
            return

        await call.message.answer('Окей! Твои интересы: ' + ', '.join([n for (_, n) in ints]))
        await call.message.delete()
        await call.answer()
        return

    if data == 'remove_all':
        crud.set_user_interests(uid, [])
        await call.answer('Удалено')
        await call.message.edit_text('Интересы удалены. Выбери новые через "Выбрать интересы".')
        return

    try:
        iid = int(data)
    except ValueError:
        await call.answer('Не понял')
        return

    cur = crud.get_user_interests(uid)
    cur_ids = [i for (i, _) in cur]
    if iid in cur_ids:
        await call.answer('Уже выбран')
        return
    if len(cur_ids) >= 3:
        await call.answer('Максимум 3 интереса', show_alert=True)
        return

    new_ids = cur_ids + [iid]
    crud.set_user_interests(uid, new_ids)

    all_ints = crud.list_all_interests()
    available = [(i, n) for (i, n) in all_ints if i not in new_ids]
    kb = build_interests_inline(available)
    text = (
        'Выбран(ы): ' + ', '.join([n for (_, n) in crud.get_user_interests(uid)]) +
        '\n\nПродолжай выбирать или нажми "Это всё".'
    )

    try:
        await call.message.edit_text(text, reply_markup=kb)
    except Exception:
        await call.message.answer(text, reply_markup=kb)

    await call.answer('Добавлено')


def register_handlers(dp):
    dp.include_router(router)

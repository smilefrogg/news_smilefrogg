from aiogram.types import ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton


def main_menu() -> ReplyKeyboardMarkup:
    kb = ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="Выбрать интересы")],
            [KeyboardButton(text="Мои интересы")],
            [KeyboardButton(text="Получить новости сейчас")],
            [KeyboardButton(text="Отписаться")]
        ],
        resize_keyboard=True
    )
    return kb


def build_interests_inline(available: list[tuple[int, str]]) -> InlineKeyboardMarkup:
    keyboard = []
    row = []
    for idx, (iid, name) in enumerate(available, 1):
        row.append(InlineKeyboardButton(text=name, callback_data=f"interest:{iid}"))
        if idx % 2 == 0:
            keyboard.append(row)
            row = []
    if row:
        keyboard.append(row)

    keyboard.append([InlineKeyboardButton(text='Это всё', callback_data='interest:done')])

    return InlineKeyboardMarkup(inline_keyboard=keyboard)


def make_remove_button() -> InlineKeyboardMarkup:
    kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text='Удалить все интересы', callback_data='interest:remove_all')]
        ]
    )
    return kb

from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
def kb_for_post(post_hash:str, include_more:bool=True)->InlineKeyboardMarkup:
    buttons=[]
    if include_more: buttons.append([InlineKeyboardButton(text="Подробнее", callback_data=f"more:{post_hash}")])
    buttons.append([InlineKeyboardButton(text="👍 Полезно", callback_data=f"like:{post_hash}"), InlineKeyboardButton(text="👎", callback_data=f"dislike:{post_hash}")])
    return InlineKeyboardMarkup(inline_keyboard=buttons)

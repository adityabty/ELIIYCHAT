
from telegram import InlineKeyboardButton, InlineKeyboardMarkup
from config import OWNER_USERNAME, UPDATE_CHANNEL


def private_menu(bot_username):
    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton(
                "➕ Add to Group",
                url=f"https://t.me/{bot_username}?startgroup=true",
                style="success"
            )
        ],
        [
            InlineKeyboardButton(
                "🎮 Games",
                callback_data="games",
                style="success"
            ),
            InlineKeyboardButton(
                "👑 Owner",
                url=f"https://t.me/{OWNER_USERNAME}",
                style="primary"
            )
        ],
        [
            InlineKeyboardButton(
                "📢 Updates",
                url=UPDATE_CHANNEL,
                style="primary"
            )
        ]
    ])


def group_menu():
    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton(
                "🎮 Games",
                callback_data="games",
                style="success"
            )
        ],
        [
            InlineKeyboardButton(
                "📢 Updates",
                url=UPDATE_CHANNEL,
                style="primary"
            )
        ]
    ])


def games_menu():
    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton(
                "🔤 WordSeek",
                callback_data="ws:menu",
                style="success"
            )
        ],
        [
            InlineKeyboardButton(
                "⭕ XO",
                callback_data="xo",
                style="success"
            ),
            InlineKeyboardButton(
                "🧠 Quiz",
                callback_data="quiz",
                style="primary"
            )
        ],
        [
            InlineKeyboardButton(
                "✊ RPS",
                callback_data="rps",
                style="primary"
            )
        ],
        [
            InlineKeyboardButton(
                "⬅️ Back",
                callback_data="home",
                style="danger"
            )
        ]
    ])


def updates_button():
    return InlineKeyboardMarkup([[
        InlineKeyboardButton(
            "📢 Join Updates",
            url=UPDATE_CHANNEL,
            style="primary"
        )
    ]])
  

from telegram import (
    Update,
    InlineKeyboardButton,
    InlineKeyboardMarkup
)
from telegram.ext import ContextTypes

from database.requests import save_join_request
from config import UPDATE_CHANNEL


async def join_request(update: Update, context: ContextTypes.DEFAULT_TYPE):
    request = update.chat_join_request

    if not request:
        return

    user = request.from_user
    chat = request.chat

    await save_join_request(
        user_id=user.id,
        chat_id=chat.id,
        name=user.full_name
    )

    try:
        me = await context.bot.get_me()

        keyboard = InlineKeyboardMarkup([
            [
                InlineKeyboardButton(
                    "🚀 Start Bot",
                    url=f"https://t.me/{me.username}?start=join"
                )
            ],
            [
                InlineKeyboardButton(
                    "📢 Updates Channel",
                    url=UPDATE_CHANNEL
                )
            ]
        ])

        await context.bot.send_message(
            chat_id=request.user_chat_id,
            text=(
                "👋 Welcome!\n\n"
                "🔐 Complete verification to continue.\n\n"
                "👉 Click below and /start the bot "
                "to complete verification.\n\n"
                "⏳ Your join request will remain pending "
                "until an admin approves it."
            ),
            reply_markup=keyboard
        )

    except Exception as error:
        print("Join request DM error:", repr(error))

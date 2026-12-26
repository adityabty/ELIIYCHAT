
from telegram import Update
from telegram.ext import ContextTypes
from database.requests import save_join_request


async def join_request(update: Update, context: ContextTypes.DEFAULT_TYPE):
    request = update.chat_join_request

    if not request:
        return

    user = request.from_user

    await save_join_request(
        user_id=user.id,
        chat_id=request.chat.id,
        name=user.full_name
    )

    try:
        await context.bot.send_message(
            chat_id=user.id,
            text=(
                "👋 Hey! Tumne ek group join request bheji hai.\n\n"
                "Ellichat tumhari request track kar raha hai.\n"
                "Bot ko start karne ke liye neeche tap karo."
            ),
            reply_markup=__import__(
                "telegram"
            ).InlineKeyboardMarkup([[
                __import__("telegram").InlineKeyboardButton(
                    "🚀 Start Ellichat",
                    url=f"https://t.me/{context.bot.username}?start=join",
                    style="success"
                )
            ]])
        )
    except Exception as error:
        print("Join request DM unavailable:", error)
      

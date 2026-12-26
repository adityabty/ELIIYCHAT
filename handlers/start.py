
from telegram import Update
from telegram.constants import ChatType
from telegram.ext import ContextTypes

from database.users import save_user
from database.groups import save_group
from database.requests import pending_requests, mark_notified
from keyboards.inline import private_menu, group_menu
from config import START_IMAGE


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    chat = update.effective_chat
    message = update.effective_message

    if not user or not chat or not message:
        return

    await save_user(user)
    await save_group(chat)

    # Deliver pending join-request notifications in private DM
    if chat.type == ChatType.PRIVATE:
        requests = await pending_requests(user.id)

        for item in requests:
            try:
                await context.bot.send_message(
                    chat_id=user.id,
                    text="✅ Tumhari group join request receive ho gayi thi!"
                )
                await mark_notified(item["_id"])
            except Exception:
                break

    if chat.type in (ChatType.GROUP, ChatType.SUPERGROUP):
        await message.reply_text(
            f"Hey {user.first_name}! 👋\n"
            "Chalo group mein games khelte hain!",
            reply_markup=group_menu()
        )
        return

    caption = (
        f"Hey {user.first_name}! 👋\n\n"
        "Welcome to Ellichat AI!\n"
        "Yahan AI chat aur fun games dono milenge. ✨"
    )

    keyboard = private_menu(context.bot.username)

    try:
        with open(START_IMAGE, "rb") as photo:
            await message.reply_photo(
                photo=photo,
                caption=caption,
                reply_markup=keyboard
            )
    except (OSError, TypeError):
        await message.reply_text(
            caption,
            reply_markup=keyboard
        )
      

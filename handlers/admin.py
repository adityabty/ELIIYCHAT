from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes

from config import OWNER_ID
from database import mongodb
from games.wordseek import new_game


async def broadcast_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    message = update.effective_message
    user = update.effective_user

    if not user or user.id != OWNER_ID:
        return

    if not message.reply_to_message:
        await message.reply_text(
            "📢 Kisi message ko reply karke /broadcast likho."
        )
        return

    if mongodb.db is None:
        await message.reply_text("❌ Database unavailable.")
        return

    source = message.reply_to_message
    sent = 0
    failed = 0
    targets = set()

    try:
        async for item in mongodb.db.users.find({}, {"_id": 1}):
            targets.add(item["_id"])

        async for item in mongodb.db.groups.find({}, {"_id": 1}):
            targets.add(item["_id"])

    except Exception as error:
        await message.reply_text(f"❌ Database error: {error}")
        return

    status = await message.reply_text(
        f"📢 Broadcasting started...\nTotal targets: {len(targets)}"
    )

    for chat_id in targets:
        try:
            await context.bot.copy_message(
                chat_id=chat_id,
                from_chat_id=source.chat_id,
                message_id=source.message_id
            )
            sent += 1
        except Exception:
            failed += 1

    await status.edit_text(
        "✅ Broadcast completed!\n\n"
        f"📨 Successfully sent: {sent}\n"
        f"❌ Failed: {failed}\n"
        f"👥 Total targets: {len(targets)}"
    )


async def xo_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.effective_user or update.effective_user.id != OWNER_ID:
        return

    keyboard = InlineKeyboardMarkup([
        [InlineKeyboardButton("⭕ Open XO", callback_data="xo")]
    ])

    await update.effective_message.reply_text(
        "⭕ XO Challenge",
        reply_markup=keyboard
    )


async def new4_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.effective_user or update.effective_user.id != OWNER_ID:
        return

    chat_id = update.effective_chat.id
    new_game(chat_id, 4)

    await update.effective_message.reply_text(
        "🔤 WordSeek 4-letter mode started!\n30 guesses available."
    )


async def new5_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.effective_user or update.effective_user.id != OWNER_ID:
        return

    chat_id = update.effective_chat.id
    new_game(chat_id, 5)

    await update.effective_message.reply_text(
        "🔤 WordSeek 5-letter mode started!\n30 guesses available."
    )

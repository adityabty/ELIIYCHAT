from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes

from config import OWNER_ID
from database import mongodb
from games.wordseek import new_game


async def broadcast_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.effective_user or update.effective_user.id != OWNER_ID:
        return

    if mongodb.db is None:
        await update.effective_message.reply_text("❌ Database unavailable.")
        return

    message = " ".join(context.args).strip()

    if not message:
        await update.effective_message.reply_text(
            "Usage:\n/broadcast Your message"
        )
        return

    cursor = mongodb.db.users.find({}, {"_id": 1})
    sent = 0
    failed = 0

    async for user in cursor:
        try:
            await context.bot.send_message(
                chat_id=user["_id"],
                text=message
            )
            sent += 1
        except Exception:
            failed += 1

    await update.effective_message.reply_text(
        f"📢 Broadcast completed!\n\n"
        f"✅ Sent: {sent}\n"
        f"❌ Failed: {failed}"
    )


async def xo_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = InlineKeyboardMarkup([
        [InlineKeyboardButton("⭕ Open XO", callback_data="xo")]
    ])
    await update.effective_message.reply_text(
        "⭕ XO Challenge\nChoose your game mode:",
        reply_markup=keyboard
    )


async def new4_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    new_game(update.effective_chat.id, 4)
    await update.effective_message.reply_text(
        "🔤 WordSeek 4-letter mode started!\n"
        "30 attempts hain. Ab 4 letters ka word guess karo."
    )


async def new5_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    new_game(update.effective_chat.id, 5)
    await update.effective_message.reply_text(
        "🔤 WordSeek 5-letter mode started!\n"
        "30 attempts hain. Ab 5 letters ka word guess karo."
    )

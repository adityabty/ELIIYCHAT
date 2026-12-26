
import logging

from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    CallbackQueryHandler,
    ChatJoinRequestHandler,
    ContextTypes,
    filters
)

from config import BOT_TOKEN, OWNER_ID
from database.mongodb import connect_db, close_db, db
from database.users import total_users
from database.groups import total_groups

from handlers.start import start
from handlers.callbacks import callbacks
from handlers.group import group_message
from handlers.join_requests import join_request
from handlers.admin import (
    broadcast_command, xo_command,
    new4_command, new5_command
)


logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO
)

logging.getLogger("httpx").setLevel(logging.WARNING)


async def post_init(app):
    await connect_db()
    me = await app.bot.get_me()
    app.bot_data["username"] = me.username
    print(f"Ellichat @{me.username} is running!")


async def post_shutdown(app):
    await close_db()


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.effective_message.reply_text(
        "🤖 Ellichat Help\n\n"
        "/start - Start bot\n"
        "/help - Help\n"
        "/id - Show IDs\n"
        "/stats - Owner statistics\n\n"
        "Group AI ke liye bot ko mention ya reply karo."
    )


async def id_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.effective_message.reply_text(
        f"User ID: {update.effective_user.id}\n"
        f"Chat ID: {update.effective_chat.id}"
    )


async def stats_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != OWNER_ID:
        return

    users = await total_users()
    groups = await total_groups()

    await update.effective_message.reply_text(
        f"📊 Ellichat Statistics\n\n"
        f"👤 Users: {users}\n"
        f"👥 Groups: {groups}"
    )


async def error_handler(update: object, context: ContextTypes.DEFAULT_TYPE):
    logging.error(
        "Update error",
        exc_info=context.error
    )


def main():
    if not BOT_TOKEN:
        raise RuntimeError("BOT_TOKEN missing in .env")

    app = (
        Application.builder()
        .token(BOT_TOKEN)
        .post_init(post_init)
        .post_shutdown(post_shutdown)
        .build()
    )

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(CommandHandler("id", id_command))
    app.add_handler(CommandHandler("stats", stats_command))
    app.add_handler(CommandHandler("broadcast", broadcast_command))
    app.add_handler(CommandHandler("xo", xo_command))
    app.add_handler(CommandHandler("new4", new4_command))
    app.add_handler(CommandHandler("new5", new5_command))

    app.add_handler(CallbackQueryHandler(callbacks))
    app.add_handler(ChatJoinRequestHandler(join_request))

    app.add_handler(
        MessageHandler(
            filters.TEXT & ~filters.COMMAND,
            group_message
        )
    )

    app.add_error_handler(error_handler)

    print("Starting Ellichat V2...")
    app.run_polling(
        allowed_updates=Update.ALL_TYPES,
        drop_pending_updates=False
    )


if __name__ == "__main__":
    main()
    

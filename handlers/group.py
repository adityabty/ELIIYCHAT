import re
from html import escape

from telegram import Update
from telegram.constants import ChatType
from telegram.ext import ContextTypes

from database.users import save_user
from database.groups import save_group
from games.wordseek import check_guess
from games.wordseek_ui import send_wordseek_message
from services.ai import ask_ai


async def group_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    message = update.effective_message
    chat = update.effective_chat
    user = update.effective_user

    if not message or not message.text or not user or user.is_bot:
        return

    await save_user(user)

    if chat.type == ChatType.PRIVATE:
        answer = await ask_ai([
            {
                "role": "system",
                "content": "You are Ellichat, a friendly AI assistant. Reply naturally in Hinglish. Be helpful and concise."
            },
            {"role": "user", "content": message.text}
        ])
        await message.reply_text(answer)
        return

    await save_group(chat)

    result = check_guess(chat.id, user.id, message.text)

    if result:
        if "error" in result:
            return

        length = len(result["guess"])
        history = result.get("history") or [{
            "guess": result["guess"],
            "feedback": result["feedback"]
        }]

        try:
            await send_wordseek_message(
                context.bot,
                chat.id,
                length,
                result["attempts"],
                history,
                message.message_id
            )
        except Exception as error:
            print("WordSeek Rich API error:", repr(error))
            await message.reply_text(
                f"🔤 WordSeek\n\n"
                f"{length}-letter mode\n"
                f"{result['attempts']}/30 guesses\n\n"
                f"{result['feedback']} {result['guess']}"
            )

        if result["won"]:
            await message.reply_text(
                f"🏆 {escape(user.first_name)} jeet gaye!"
            )
        elif result["finished"]:
            await message.reply_text(
                f"⏰ Round over!\nCorrect word: {result['answer']}"
            )
        return

    me = await context.bot.get_me()
    username = me.username or ""

    mentioned = (
        f"@{username}".lower() in message.text.lower()
        if username else False
    )

    replied = (
        message.reply_to_message is not None
        and message.reply_to_message.from_user is not None
        and message.reply_to_message.from_user.id == me.id
    )

    if not (mentioned or replied):
        return

    text = message.text

    if username:
        text = re.sub(
            rf"@{re.escape(username)}",
            "",
            text,
            flags=re.IGNORECASE
        ).strip()

    if not text and not replied:
        text = "Hello!"

    answer = await ask_ai([
        {
            "role": "system",
            "content": "You are Ellichat. Reply naturally in friendly Hinglish."
        },
        {"role": "user", "content": text or "Reply to the user's message."}
    ])

    await message.reply_text(answer)


from telegram import Update
from telegram.constants import ChatType
from telegram.ext import ContextTypes

from database.users import save_user
from database.groups import save_group
from games.wordseek import check_guess
from services.ai import ask_ai


async def group_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    message = update.effective_message
    chat = update.effective_chat
    user = update.effective_user

    if not message or not message.text or not user:
        return

    await save_user(user)
    await save_group(chat)

    if chat.type == ChatType.PRIVATE:
        return

    # Active WordSeek game: group members can submit guesses
    result = check_guess(chat.id, user.id, message.text)

    if result:
        if "error" in result:
            return

        response = (
            f"🔤 {result['guess']}\n"
            f"{result['feedback']}\n\n"
            f"Attempt: {result['attempts']}/30"
        )

        if result["won"]:
            response += f"\n\n🏆 {user.first_name} jeet gaye!"
        elif result["finished"]:
            response += (
                f"\n\n⏰ Round over!\n"
                f"Correct word: {result['answer']}"
            )

        await message.reply_text(response)
        return

    # AI only on mention or reply to bot
    me = await context.bot.get_me()
    mentioned = f"@{me.username}".lower() in message.text.lower()

    replied = (
        message.reply_to_message is not None
        and message.reply_to_message.from_user is not None
        and message.reply_to_message.from_user.id == me.id
    )

    if not (mentioned or replied):
        return

    text = message.text.replace(f"@{me.username}", "").strip()

    answer = await ask_ai([
        {
            "role": "system",
            "content": "You are Ellichat. Reply naturally in friendly Hinglish."
        },
        {"role": "user", "content": text}
    ])

    await message.reply_text(answer)
    

from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes

from keyboards.inline import games_menu, updates_button
from games.wordseek import new_game, end_game
from games.wordseek_ui import send_wordseek_message
from games.arcade import (
    xo_menu, xo_start, xo_bot_start, xo_join, xo_move,
    quiz_start, quiz_question, quiz_answer,
    rps_play, rps_menu, xo_games, quiz_games
)


async def edit_screen(query, text, keyboard=None):
    if query.message.photo:
        await query.message.reply_text(text, reply_markup=keyboard)
    else:
        await query.edit_message_text(text, reply_markup=keyboard)


async def callbacks(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    data = query.data
    chat_id = query.message.chat_id
    user = query.from_user

    if data == "home":
        await edit_screen(query, "🏠 Ellichat Home", games_menu())

    elif data == "games":
        await edit_screen(query, "🎮 Chalo, ek game choose karo!", games_menu())

    elif data == "ws:menu":
        keyboard = InlineKeyboardMarkup([
            [
                InlineKeyboardButton("4 Letters", callback_data="ws:4"),
                InlineKeyboardButton("5 Letters", callback_data="ws:5")
            ],
            [InlineKeyboardButton("⬅️ Back", callback_data="games")]
        ])
        await edit_screen(
            query,
            "🔤 WORDSEEK\n\n🟩 Correct position\n🟨 Wrong position\n⬛ Letter not present\n\n30 attempts.",
            keyboard
        )

    elif data in ("ws:4", "ws:5"):
        length = int(data.split(":")[1])
        new_game(chat_id, length)
        await edit_screen(
            query,
            f"🔤 <b>WordSeek</b>\n\n<b>{length}-letter mode</b>\n\n<i>0/30 guesses</i>",
            updates_button()
        )

    elif data == "ws:stop":
        answer = end_game(chat_id)
        await edit_screen(
            query,
            f"Game stopped. Word tha: {answer or 'No active game'}",
            games_menu()
        )

    elif data == "xo":
        await edit_screen(
            query,
            "⭕ XO Challenge\n\nChoose your game mode:",
            xo_menu()
        )

    elif data == "xo:bot":
        text, keyboard = xo_bot_start(chat_id, user)
        await edit_screen(query, text, keyboard)

    elif data == "xo:friend":
        keyboard = xo_start(chat_id, user)
        await edit_screen(
            query,
            f"⭕ XO Challenge\n\n{user.first_name} ne game start kiya hai.\nDusra player Join XO dabaye!",
            keyboard
        )

    elif data == "xo:join":
        text, keyboard = xo_join(chat_id, user)
        if keyboard is None:
            await query.message.reply_text(text)
        else:
            await edit_screen(query, text, keyboard)

    elif data == "xo:cancel":
        xo_games.pop(chat_id, None)
        await edit_screen(query, "XO game cancelled.", games_menu())

    elif data.startswith("xo:move:"):
        cell = int(data.split(":")[2])
        text, keyboard, finished = xo_move(chat_id, user, cell)

        if keyboard is None and finished:
            await edit_screen(query, text, games_menu())
        elif keyboard is None:
            await query.message.reply_text(text)
        else:
            await edit_screen(query, text, keyboard)

    elif data == "quiz":
        text, keyboard = quiz_start(chat_id)
        await edit_screen(query, text, keyboard)

    elif data == "quiz:next":
        if chat_id not in quiz_games:
            await edit_screen(query, "Quiz khatam ho gaya.", games_menu())
        else:
            text, keyboard = quiz_question(chat_id)
            await edit_screen(query, text, keyboard)

    elif data.startswith("quiz:ans:"):
        answer = int(data.split(":")[2])
        text, keyboard = quiz_answer(chat_id, answer)
        await edit_screen(query, text, keyboard)

    elif data == "rps":
        await edit_screen(
            query,
            "✊ Rock Paper Scissors\n\nApna move choose karo:",
            rps_menu()
        )

    elif data.startswith("rps:"):
        choice = data.split(":")[1]
        if choice not in ("rock", "paper", "scissors"):
            return

        result = rps_play(choice)
        await edit_screen(
            query,
            f"✊ Rock Paper Scissors\n\n{result}\n\nPlay again?",
            rps_menu()
        )

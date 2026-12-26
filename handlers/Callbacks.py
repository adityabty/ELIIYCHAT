
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes

from keyboards.inline import private_menu, games_menu, updates_button
from games.wordseek import new_game, end_game


async def callbacks(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    data = query.data
    chat_id = query.message.chat_id

    if data == "home":
        await query.edit_message_text(
            "🏠 Ellichat Home",
            reply_markup=games_menu()
        )

    elif data == "games":
        await query.edit_message_text(
            "🎮 Chalo, ek game choose karo!",
            reply_markup=games_menu()
        )

    elif data == "ws:menu":
        keyboard = InlineKeyboardMarkup([
            [
                InlineKeyboardButton(
                    "4 Letters",
                    callback_data="ws:4",
                    style="success"
                ),
                InlineKeyboardButton(
                    "5 Letters",
                    callback_data="ws:5",
                    style="primary"
                )
            ],
            [
                InlineKeyboardButton(
                    "⬅️ Back",
                    callback_data="games",
                    style="danger"
                )
            ]
        ])

        await query.edit_message_text(
            "🔤 WORDSEEK\n\n"
            "Hidden word guess karo!\n"
            "🟩 Correct position\n"
            "🟨 Wrong position\n"
            "⬛ Letter not present\n\n"
            "30 attempts milenge.",
            reply_markup=keyboard
        )

    elif data in ("ws:4", "ws:5"):
        length = int(data.split(":")[1])
        new_game(chat_id, length)

        await query.edit_message_text(
            f"🔤 WordSeek {length}-letter mode started!\n\n"
            f"30 attempts hain. Ab {length} letters ka word "
            "group mein message karke guess karo.\n\n"
            "Example: " + ("GAME" if length == 4 else "APPLE"),
            reply_markup=updates_button()
        )

    elif data == "ws:stop":
        answer = end_game(chat_id)
        await query.edit_message_text(
            f"Game stopped. Word tha: {answer or 'No active game'}",
            reply_markup=updates_button()
        )

    elif data == "xo":
        await query.edit_message_text(
            "⭕ XO module next release mein enable hoga.",
            reply_markup=games_menu()
        )

    elif data == "quiz":
        await query.edit_message_text(
            "🧠 Quiz module next release mein enable hoga.",
            reply_markup=games_menu()
        )

    elif data == "rps":
        await query.edit_message_text(
            "✊ RPS module next release mein enable hoga.",
            reply_markup=games_menu()
        )
        

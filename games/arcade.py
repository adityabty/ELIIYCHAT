import random
from telegram import InlineKeyboardButton, InlineKeyboardMarkup

xo_games = {}
quiz_games = {}

QUESTIONS = [
    ("India ki capital kya hai?", ["Mumbai", "New Delhi", "Kolkata", "Chennai"], 1),
    ("H2O ka common name kya hai?", ["Oxygen", "Hydrogen", "Water", "Salt"], 2),
    ("Solar system ka sabse bada planet?", ["Earth", "Mars", "Jupiter", "Venus"], 2),
    ("7 × 8 kitna hota hai?", ["54", "56", "64", "48"], 1),
    ("Computer ka brain kise kehte hain?", ["CPU", "Mouse", "Monitor", "Keyboard"], 0),
    ("Ek week mein kitne din hote hain?", ["5", "6", "7", "8"], 2),
]


def xo_menu():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("🤖 Play with Bot", callback_data="xo:bot")],
        [InlineKeyboardButton("👥 Play with Friend", callback_data="xo:friend")],
        [InlineKeyboardButton("⬅️ Games Menu", callback_data="games")]
    ])


def xo_start(chat_id, user):
    xo_games[chat_id] = {
        "mode": "friend",
        "players": [user.id],
        "names": [user.first_name],
        "board": [" "] * 9,
        "turn": 0
    }
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("Join XO", callback_data="xo:join")],
        [InlineKeyboardButton("Cancel", callback_data="xo:cancel")]
    ])


def xo_bot_start(chat_id, user):
    xo_games[chat_id] = {
        "mode": "bot",
        "players": [user.id],
        "names": [user.first_name, "Ellichat Bot"],
        "board": [" "] * 9,
        "turn": 0
    }
    return (
        f"🤖 XO vs Bot started!\n\n"
        f"❌ {user.first_name}\n"
        f"⭕ Ellichat Bot\n\n"
        f"Your turn! Tum ❌ ho.",
        xo_board(chat_id)
    )


def xo_board(chat_id):
    game = xo_games[chat_id]
    buttons = []
    for row in range(3):
        line = []
        for col in range(3):
            index = row * 3 + col
            value = game["board"][index]
            line.append(InlineKeyboardButton(
                value if value != " " else "▫️",
                callback_data=f"xo:move:{index}"
            ))
        buttons.append(line)
    return InlineKeyboardMarkup(buttons)


def xo_join(chat_id, user):
    game = xo_games.get(chat_id)
    if not game:
        return "No active XO game.", None
    if game["mode"] != "friend":
        return "Ye bot wala game hai.", None
    if user.id in game["players"]:
        return "Tum already game mein ho.", None
    if len(game["players"]) >= 2:
        return "Game already full hai.", None

    game["players"].append(user.id)
    game["names"].append(user.first_name)

    return (
        f"⭕ XO Started!\n\n"
        f"❌ {game['names'][0]}\n"
        f"⭕ {game['names'][1]}\n\n"
        f"❌ {game['names'][0]} ki turn.",
        xo_board(chat_id)
    )


def winner(board, symbol):
    lines = [
        (0, 1, 2), (3, 4, 5), (6, 7, 8),
        (0, 3, 6), (1, 4, 7), (2, 5, 8),
        (0, 4, 8), (2, 4, 6)
    ]
    return any(all(board[i] == symbol for i in line) for line in lines)


def minimax(board, maximizing):
    if winner(board, "⭕"):
        return 1
    if winner(board, "❌"):
        return -1
    if " " not in board:
        return 0

    scores = []
    for i in range(9):
        if board[i] == " ":
            board[i] = "⭕" if maximizing else "❌"
            scores.append(minimax(board, not maximizing))
            board[i] = " "

    return max(scores) if maximizing else min(scores)


def bot_move(board):
    best_score = -999
    best_moves = []

    for i in range(9):
        if board[i] == " ":
            board[i] = "⭕"
            score = minimax(board, False)
            board[i] = " "

            if score > best_score:
                best_score = score
                best_moves = [i]
            elif score == best_score:
                best_moves.append(i)

    if best_moves:
        board[random.choice(best_moves)] = "⭕"


def xo_move(chat_id, user, cell):
    game = xo_games.get(chat_id)

    if not game:
        return "Game active nahi hai.", None, True

    if cell < 0 or cell > 8:
        return "Invalid move.", None, False

    if game["mode"] == "bot":
        if game["players"][0] != user.id:
            return "Ye tumhara game nahi hai.", None, False

        if game["board"][cell] != " ":
            return "Ye box already filled hai.", None, False

        if winner(game["board"], "❌") or winner(game["board"], "⭕"):
            return "Game khatam ho chuka hai.", None, True

        game["board"][cell] = "❌"

        if winner(game["board"], "❌"):
            xo_games.pop(chat_id, None)
            return f"🏆 {user.first_name} jeet gaye!\n\n❌ You defeated Ellichat Bot!", None, True

        if " " not in game["board"]:
            xo_games.pop(chat_id, None)
            return "🤝 Match Draw ho gaya!", None, True

        bot_move(game["board"])

        if winner(game["board"], "⭕"):
            xo_games.pop(chat_id, None)
            return "🤖 Ellichat Bot jeet gaya!\n\nBetter luck next time!", None, True

        if " " not in game["board"]:
            xo_games.pop(chat_id, None)
            return "🤝 Match Draw ho gaya!", None, True

        return (
            f"🤖 XO vs Bot\n\n"
            f"❌ {user.first_name}\n"
            f"⭕ Ellichat Bot\n\n"
            f"Your turn again!",
            xo_board(chat_id),
            False
        )

    if len(game["players"]) != 2:
        return "Dusre player ka wait ho raha hai.", None, False

    turn = game["turn"]

    if game["players"][turn] != user.id:
        return "Abhi tumhari turn nahi hai.", None, False

    if game["board"][cell] != " ":
        return "Ye box already filled hai.", None, False

    symbol = "❌" if turn == 0 else "⭕"
    game["board"][cell] = symbol

    if winner(game["board"], symbol):
        name = game["names"][turn]
        xo_games.pop(chat_id, None)
        return f"🏆 {name} jeet gaye! ({symbol})", None, True

    if " " not in game["board"]:
        xo_games.pop(chat_id, None)
        return "🤝 Match Draw ho gaya!", None, True

    game["turn"] = 1 - turn
    next_name = game["names"][game["turn"]]
    next_symbol = "❌" if game["turn"] == 0 else "⭕"

    return (
        f"⭕ XO Game\n\n"
        f"❌ {game['names'][0]}\n"
        f"⭕ {game['names'][1]}\n\n"
        f"Ab {next_symbol} {next_name} ki turn.",
        xo_board(chat_id),
        False
    )


def quiz_start(chat_id):
    questions = random.sample(QUESTIONS, min(5, len(QUESTIONS)))
    quiz_games[chat_id] = {
        "questions": questions,
        "index": 0,
        "score": 0
    }
    return quiz_question(chat_id)


def quiz_question(chat_id):
    game = quiz_games[chat_id]
    q, options, correct = game["questions"][game["index"]]
    buttons = [
        [InlineKeyboardButton(
            f"{'ABCD'[i]}. {option}",
            callback_data=f"quiz:ans:{i}"
        )]
        for i, option in enumerate(options)
    ]
    return (
        f"🧠 Quiz | Question {game['index'] + 1}/5\n\n{q}",
        InlineKeyboardMarkup(buttons)
    )


def quiz_answer(chat_id, answer):
    game = quiz_games.get(chat_id)
    if not game:
        return "Quiz khatam ho chuka hai.", None

    q, options, correct = game["questions"][game["index"]]

    if answer == correct:
        game["score"] += 1
        result = "✅ Correct answer!"
    else:
        result = f"❌ Wrong! Correct answer: {options[correct]}"

    game["index"] += 1

    if game["index"] >= len(game["questions"]):
        score = game["score"]
        quiz_games.pop(chat_id, None)
        return (
            f"{result}\n\n🏁 Quiz completed!\nYour score: {score}/5",
            InlineKeyboardMarkup([
                [InlineKeyboardButton("Play Again", callback_data="quiz")],
                [InlineKeyboardButton("Games Menu", callback_data="games")]
            ])
        )

    return result, InlineKeyboardMarkup([[
        InlineKeyboardButton("Next Question ➡️", callback_data="quiz:next")
    ]])


def rps_play(choice):
    options = ["rock", "paper", "scissors"]
    bot = random.choice(options)
    icons = {"rock": "✊", "paper": "✋", "scissors": "✌️"}

    if choice == bot:
        result = "🤝 Draw!"
    elif (choice, bot) in [
        ("rock", "scissors"),
        ("paper", "rock"),
        ("scissors", "paper")
    ]:
        result = "🏆 You win!"
    else:
        result = "🤖 Bot wins!"

    return f"You: {icons[choice]}\nBot: {icons[bot]}\n\n{result}"


def rps_menu():
    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton("✊ Rock", callback_data="rps:rock"),
            InlineKeyboardButton("✋ Paper", callback_data="rps:paper"),
            InlineKeyboardButton("✌️ Scissors", callback_data="rps:scissors")
        ],
        [InlineKeyboardButton("⬅️ Games Menu", callback_data="games")]
    ])

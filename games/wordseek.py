
import random

WORDS = {
    4: [
        "GAME", "WORD", "LOVE", "STAR", "MOON",
        "PLAY", "TREE", "FISH", "BOOK", "BLUE",
        "MIND", "TIME", "HOPE", "RAIN"
    ],
    5: [
        "APPLE", "GRAPE", "BRAIN", "CHAIR",
        "PLANT", "SMILE", "WORLD", "NIGHT",
        "MUSIC", "DREAM", "STONE", "HEART"
    ]
}

# In-memory active games. Persistent sessions will be added
# with the next game/database upgrade.
active_games = {}


def new_game(chat_id, length):
    if length not in WORDS:
        raise ValueError("Word length must be 4 or 5")

    word = random.choice(WORDS[length])

    active_games[chat_id] = {
        "word": word,
        "length": length,
        "attempts": 0,
        "max_attempts": 30,
        "players": {}
    }

    return word


def check_guess(chat_id, user_id, guess):
    game = active_games.get(chat_id)

    if not game:
        return None

    guess = guess.strip().upper()

    if len(guess) != game["length"] or not guess.isalpha():
        return {"error": f"Exactly {game['length']} letters required."}

    if game["attempts"] >= game["max_attempts"]:
        return {"error": "Round over. Start a new game!"}

    target = game["word"]
    result = ["⬛"] * len(target)
    remaining = {}

    # First pass: exact matches
    for i, letter in enumerate(guess):
        if letter == target[i]:
            result[i] = "🟩"
        else:
            remaining[target[i]] = remaining.get(target[i], 0) + 1

    # Second pass: misplaced matches
    for i, letter in enumerate(guess):
        if result[i] == "🟩":
            continue

        if remaining.get(letter, 0) > 0:
            result[i] = "🟨"
            remaining[letter] -= 1

    game["attempts"] += 1
    game["players"][user_id] = (
        game["players"].get(user_id, 0) + 1
    )

    won = guess == target
    finished = won or game["attempts"] >= game["max_attempts"]

    if finished:
        active_games.pop(chat_id, None)

    return {
        "guess": guess,
        "feedback": "".join(result),
        "won": won,
        "finished": finished,
        "answer": target if finished else None,
        "attempts": game["attempts"]
    }


def end_game(chat_id):
    game = active_games.pop(chat_id, None)
    return game["word"] if game else None
    

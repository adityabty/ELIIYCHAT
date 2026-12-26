from io import BytesIO
from PIL import Image, ImageDraw, ImageFont


COLORS = {
    "⬛": ("#392b3b", "#f16f83"),
    "🟨": ("#263d55", "#3998dc"),
    "🟩": ("#21483c", "#35c77d"),
}


def make_tiles(history):
    tile = 68
    gap = 12
    padding = 16
    row_gap = 12

    rows = len(history)
    if not rows:
        return None

    letters = len(history[0]["guess"])

    width = padding * 2 + letters * tile + (letters - 1) * gap
    height = padding * 2 + rows * tile + (rows - 1) * row_gap

    image = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)

    try:
        font = ImageFont.truetype(
            "/system/fonts/Roboto-Bold.ttf", 38
        )
    except OSError:
        font = ImageFont.load_default(size=38)

    for row_index, item in enumerate(history):
        for col, (letter, feedback) in enumerate(
            zip(item["guess"], item["feedback"])
        ):
            x = padding + col * (tile + gap)
            y = padding + row_index * (tile + row_gap)

            background, foreground = COLORS.get(
                feedback, COLORS["⬛"]
            )

            draw.ellipse(
                (x, y, x + tile, y + tile),
                fill=background
            )

            draw.text(
                (x + tile / 2, y + tile / 2),
                letter,
                fill=foreground,
                font=font,
                anchor="mm"
            )

    output = BytesIO()
    image.save(output, format="PNG")
    output.seek(0)
    output.name = "wordseek_tiles.png"
    return output


async def send_wordseek_message(
    bot,
    chat_id,
    length,
    attempts=0,
    history=None,
    reply_to_message_id=None
):
    history = history or []

    if not history:
        return None

    photo = make_tiles(history)

    return await bot.send_photo(
        chat_id=chat_id,
        photo=photo,
        reply_to_message_id=reply_to_message_id
    )

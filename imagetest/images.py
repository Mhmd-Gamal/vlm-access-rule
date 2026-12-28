"""Draw a request as a plain note: black text on white, sizes in multiples of the 28-pixel patches of Qwen2-VL."""
import base64
import io

from PIL import Image, ImageDraw, ImageFont

WIDTH, PAD, SIZE, PATCH = 448, 18, 20, 28


def wrap(text, font, width):
    lines, line = [], ""
    for word in text.split():
        trial = f"{line} {word}".strip()
        if font.getlength(trial) <= width:
            line = trial
        else:
            lines.append(line)
            line = word
    return lines + [line]


def note(text):
    font = ImageFont.load_default(SIZE)
    lines = wrap(text, font, WIDTH - 2 * PAD)
    step = SIZE + 8
    height = -(-(2 * PAD + step * len(lines)) // PATCH) * PATCH
    img = Image.new("RGB", (WIDTH, height), "white")
    draw = ImageDraw.Draw(img)
    for i, line in enumerate(lines):
        draw.text((PAD, PAD + i * step), line, fill="black", font=font)
    return img


def decoy(text, company):
    """An image of the same size as the note for `text`, showing only the company name."""
    img = Image.new("RGB", note(text).size, "white")
    ImageDraw.Draw(img).text((PAD, PAD), company, fill="black", font=ImageFont.load_default(SIZE))
    return img


def data_url(img):
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode()

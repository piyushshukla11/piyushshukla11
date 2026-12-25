"""Shared look for the profile art.

Everything is drawn small (320 px wide = the full README column) and scaled up 4x with hard edges, so
one "pixel" is the same size in every image on the page.
"""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
GAME = ROOT / "assets" / "game"
ICONS = ROOT / "assets" / "icons"
FONT = ImageFont.truetype(str(ROOT / "assets" / "fonts" / "PressStart2P-Regular.ttf"), 8, layout_engine=ImageFont.Layout.BASIC)
FONT_BIG = ImageFont.truetype(str(ROOT / "assets" / "fonts" / "PressStart2P-Regular.ttf"), 16, layout_engine=ImageFont.Layout.BASIC)
SCALE = 4
WIDTH = 320

INK = "#0d0f1f"
NAVY = "#161b3a"
NAVY_LIT = "#1f2752"
SLOT = "#0f1330"
WHITE = "#f4f4f4"
GREY = "#94b0c2"
SLATE = "#566c86"
CYAN = "#73eff7"
BLUE = "#41a6f6"
DEEP = "#3b5dc9"
LIME = "#a7f070"
GREEN = "#38b764"
TEAL = "#257179"
GOLD = "#ffcd75"
ORANGE = "#ef7d57"
RED = "#b13e53"
HOT = "#ff5d6c"


def new(width, height, fill=(0, 0, 0, 0)):
    im = Image.new("RGBA", (width, height), fill)
    d = ImageDraw.Draw(im)
    d.fontmode = "1"
    return im, d


def text(d, x, y, s, fill=WHITE, shadow=INK, big=False):
    f = FONT_BIG if big else FONT
    if shadow:
        d.text((x + (2 if big else 1), y + (2 if big else 1)), s, font=f, fill=shadow)
    d.text((x, y), s, font=f, fill=fill)


def window(d, x, y, w, h):
    """A JRPG menu window: dark rim, bright line, soft inner line, notched corners."""
    x1, y1 = x + w - 1, y + h - 1
    d.rectangle((x + 2, y, x1 - 2, y1), fill=INK)
    d.rectangle((x, y + 2, x1, y1 - 2), fill=INK)
    d.rectangle((x + 1, y + 1, x1 - 1, y1 - 1), fill=INK)
    d.rectangle((x + 2, y + 1, x1 - 2, y1 - 1), fill=WHITE)
    d.rectangle((x + 1, y + 2, x1 - 1, y1 - 2), fill=WHITE)
    d.rectangle((x + 3, y + 2, x1 - 3, y1 - 2), fill=SLATE)
    d.rectangle((x + 2, y + 3, x1 - 2, y1 - 3), fill=SLATE)
    d.rectangle((x + 3, y + 3, x1 - 3, y1 - 3), fill=NAVY)
    d.rectangle((x + 3, y + 3, x1 - 3, y + 3 + (h - 6) // 3), fill=NAVY_LIT)
    for i in range(x + 3, x1 - 2, 2):  # checkered edge between the two blues
        d.point((i, y + 4 + (h - 6) // 3), fill=NAVY_LIT)


def sprite(im, rows, x, y, colors, flip=False):
    for j, row in enumerate(rows):
        for i, ch in enumerate(reversed(row) if flip else row):
            if ch in colors and 0 <= x + i < im.width and 0 <= y + j < im.height:
                im.putpixel((x + i, y + j), rgba(colors[ch]))


def rgba(c):
    if isinstance(c, tuple):
        return c if len(c) == 4 else (*c, 255)
    return tuple(int(c[i : i + 2], 16) for i in (1, 3, 5)) + (255,)


def up(im):
    return im.resize((im.width * SCALE, im.height * SCALE), Image.NEAREST)


def save(im, name):
    GAME.mkdir(parents=True, exist_ok=True)
    up(im).save(GAME / f"{name}.png", optimize=True)


def save_anim(frames, name, ms, still=-1):
    """An animated WebP plus a still PNG for people who prefer reduced motion."""
    GAME.mkdir(parents=True, exist_ok=True)
    big = [up(f) for f in frames]
    durations = ms if isinstance(ms, list) else [ms] * len(big)
    big[0].save(GAME / f"{name}.webp", save_all=True, append_images=big[1:], duration=durations, loop=0, lossless=True, quality=70, method=4)
    big[still].save(GAME / f"{name}.png", optimize=True)

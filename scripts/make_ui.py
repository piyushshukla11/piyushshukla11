#!/usr/bin/env python3
"""Everything on the page that isn't the banner or live data: dialogue box, menu buttons, inventory, campfire."""

import math

from actors import BODY, HEAD, HEAD_BLINK, block, flame, outline, paint
from pixel import (BLUE, CYAN, DEEP, GOLD, GREEN, GREY, HOT, ICONS, INK, LIME, NAVY, ORANGE, RED, SLATE, SLOT, WHITE, WIDTH,
                   Image, ImageDraw, new, rgba, save, save_anim, sprite, text, window)
from scenery import BAYER, draw_stars, ground, ridge, sky, stars, tree

# ------------------------------------------------------------------ dialogue
PAGES = [
    ["Hey! I'm Piyush, a game dev.", "I like finding out how things", "work, from the ground up."],
    ["Lately that means digging in", "game engines and sending", "fixes back."],
    ["My one rule: keep building."],
]


def dialogue():
    h = 62
    base, d = new(WIDTH, h)
    window(d, 0, 0, WIDTH, h)
    d.rectangle((9, 10, 50, 51), fill=INK)
    d.rectangle((10, 11, 49, 50), fill=DEEP)
    d.rectangle((10, 11, 49, 24), fill=BLUE)
    for i in range(10, 50, 2):
        d.point((i, 25), fill=BLUE)
    frames, ms = [], []

    def shot(page, shown, talk, blink, arrow):
        im = base.copy()
        d = ImageDraw.Draw(im)
        d.fontmode = "1"
        face, _ = new(16, 20)
        paint(face, BODY, 2, 11 + (1 if talk else 0))
        paint(face, HEAD_BLINK if blink else HEAD, 2, 2)
        if talk:
            face.putpixel((9, 10), rgba("#7a2c3c"))
            face.putpixel((10, 10), rgba("#7a2c3c"))
        im.alpha_composite(face.resize((48, 60), Image.NEAREST).crop((4, 6, 44, 46)), (10, 11))
        left = shown
        for i, line in enumerate(page):
            text(d, 62, 13 + i * 14, line[: max(0, left)])
            left -= len(line)
        if arrow:
            for i in range(4):
                d.line((304 + i, 49 + i, 310 - i, 49 + i), fill=GOLD)
        return im

    still = 0
    for page in PAGES:
        total = sum(map(len, page))
        for shown in range(2, total + 2, 2):
            frames.append(shot(page, shown, shown % 8 < 4, False, False))
            ms.append(70)
        if page is PAGES[0]:
            still = len(frames)
        for k in range(6):
            frames.append(shot(page, total, False, k == 3, k % 2 == 0))
            ms.append(150 if k == 3 else 420)
    save_anim(frames, "dialogue", ms, still=still)


# ------------------------------------------------------------------ menu buttons
GLYPHS = {
    "portfolio": ["...XX...", "..XXXX..", ".XXXXXX.", "XXXXXXXX", ".XX..XX.", ".XX..XX.", ".XXXXXX.", "........"],
    "linkedin": ["XX......", "XX......", "........", "XX.XXXX.", "XX.XX.XX", "XX.XX.XX", "XX.XX.XX", "........"],
    "email": ["XXXXXXXX", "X.XXXX.X", "XX.XX.XX", "XXX..XXX", "XXXXXXXX", "XXXXXXXX", "........", "........"],
    "leetcode": ["..X..X..", ".X....X.", "X......X", "X......X", ".X....X.", "..X..X..", "........", "........"],
}
BUTTONS = [
    ("portfolio", "PORTFOLIO", GREEN, LIME, "#1f7a4d"),
    ("linkedin", "LINKEDIN", BLUE, CYAN, DEEP),
    ("email", "EMAIL", RED, HOT, "#6e2140"),
    ("x", "X", SLATE, GREY, "#333c57"),
    ("leetcode", "LEETCODE", ORANGE, GOLD, "#a8483a"),
]


def buttons():
    for name, label, face, lit, low in BUTTONS:
        w, h = 100, 24
        im, d = new(w, h)
        d.rectangle((2, 0, w - 3, h - 1), fill=INK)
        d.rectangle((0, 2, w - 1, h - 3), fill=INK)
        d.rectangle((2, 2, w - 3, h - 3), fill=low)
        d.rectangle((2, 2, w - 3, h - 7), fill=face)
        d.rectangle((2, 2, w - 3, 3), fill=lit)
        d.rectangle((2, 2, 3, h - 7), fill=lit)
        gap = 12 if name in GLYPHS else 0
        x = (w - (gap + len(label) * 8)) // 2
        if gap:
            sprite(im, GLYPHS[name], x + 1, 8, {"X": INK})
            sprite(im, GLYPHS[name], x, 7, {"X": WHITE})
        text(d, x + gap, 7, label)
        save(im, f"btn-{name}")


# ------------------------------------------------------------------ inventory
ITEMS = [
    ("unity", "UNITY", "Engine", WHITE),
    (None, "C#", "Language", LIME),
    ("threedotjs", "THREE.JS", "3D library", WHITE),
    ("blender", "BLENDER", "3D tool", ORANGE),
    ("c", "C", "Language", BLUE),
    ("openjdk", "JAVA", "Language", GOLD),
    ("kotlin", "KOTLIN", "Language", "#b48cff"),
    ("python", "PYTHON", "Language", CYAN),
    ("javascript", "JAVASCRIPT", "Language", GOLD),
    ("react", "REACT", "Library", CYAN),
    ("mysql", "MYSQL", "Database", BLUE),
    ("git", "GIT", "Saves games", HOT),
]
COLS, CELL = 6, 31


def draw_icon(d, name, x, y, c):
    """Logos too fine for 22 pixels get a hand-drawn stand-in. True if one was drawn."""
    if name == "openjdk":  # a cup of coffee
        d.rectangle((x + 3, y + 9, x + 15, y + 17), fill=c)
        d.rectangle((x + 5, y + 18, x + 13, y + 18), fill=c)
        d.rectangle((x + 16, y + 10, x + 19, y + 15), fill=c)
        d.rectangle((x + 16, y + 12, x + 17, y + 13), fill=SLOT)
        d.rectangle((x + 1, y + 20, x + 18, y + 21), fill=c)
        for sx in (6, 11):
            for k in range(6):
                d.point((x + sx + (k // 2) % 2, y + 1 + k), fill=c)
                d.point((x + sx + 1 + (k // 2) % 2, y + 1 + k), fill=c)
    elif name == "mysql":  # a stack of disks
        for k in range(3):
            t = y + 1 + k * 7
            d.rectangle((x + 4, t, x + 17, t + 5), fill=c)
            d.rectangle((x + 2, t + 1, x + 19, t + 4), fill=c)
            d.rectangle((x + 14, t + 3, x + 16, t + 3), fill=SLOT)
    elif name == "threedotjs":  # a wireframe cube
        d.line((x + 11, y + 1, x + 20, y + 6), fill=c)
        d.line((x + 11, y + 1, x + 2, y + 6), fill=c)
        d.line((x + 2, y + 6, x + 11, y + 11), fill=c)
        d.line((x + 20, y + 6, x + 11, y + 11), fill=c)
        for lx, a, b in ((2, 6, 16), (20, 6, 16), (11, 11, 21)):
            d.line((x + lx, y + a, x + lx, y + b), fill=c)
        d.line((x + 2, y + 16, x + 11, y + 21), fill=c)
        d.line((x + 20, y + 16, x + 11, y + 21), fill=c)
    else:
        return False
    return True


def inventory():
    h = 90
    base, d = new(WIDTH, h)
    window(d, 0, 0, WIDTH, h)
    text(d, 10, 9, "INVENTORY", GOLD)
    for i, (icon, name, _, color) in enumerate(ITEMS):
        x, y = 9 + i % COLS * CELL, 21 + i // COLS * CELL
        d.rectangle((x, y, x + 28, y + 28), fill=INK)
        d.rectangle((x + 1, y + 1, x + 27, y + 27), fill=SLATE)
        d.rectangle((x + 2, y + 2, x + 27, y + 27), fill=SLOT)
        if icon and draw_icon(d, icon, x + 5, y + 5, INK):
            draw_icon(d, icon, x + 4, y + 4, color)
        elif icon:
            art = Image.open(ICONS / f"{icon}.png").convert("RGBA")
            tint = Image.new("RGBA", art.size, rgba(color))
            shade = Image.new("RGBA", art.size, rgba(INK))
            base.paste(shade, (x + 5, y + 5), art.getchannel("A"))
            base.paste(tint, (x + 4, y + 4), art.getchannel("A"))
        else:
            text(d, x + 7, y + 11, name, color)
    d.rectangle((200, 21, 309, 80), fill=SLOT)
    frames = []
    for i, (icon, name, kind, color) in enumerate(ITEMS):
        for tick in range(2):
            im = base.copy()
            d = ImageDraw.Draw(im)
            d.fontmode = "1"
            x, y = 9 + i % COLS * CELL, 21 + i // COLS * CELL
            g = tick
            for cx, cy, sx, sy in ((x - g, y - g, 1, 1), (x + 28 + g, y - g, -1, 1), (x - g, y + 28 + g, 1, -1), (x + 28 + g, y + 28 + g, -1, -1)):
                for k in range(7):
                    for t in range(2):
                        for px, py in ((cx + sx * k, cy + sy * t), (cx + sx * t, cy + sy * k)):
                            im.putpixel((px, py), rgba(GOLD))
            text(d, 208, 32, name, color)
            text(d, 208, 48, kind, GREY)
            text(d, 208, 64, "EQUIPPED", GREEN, None)
            frames.append(im)
    save_anim(frames, "inventory", 450, still=0)


# ------------------------------------------------------------------ section signs
def sign(name, label, color):
    """A small title plate, same height on every section."""
    w = 26 + len(label) * 8
    im, d = new(WIDTH, 18)
    x = (WIDTH - w) // 2
    for i in range(8, x - 6, 4):
        d.rectangle((i, 8, i + 1, 9), fill=SLATE)
        d.rectangle((WIDTH - i - 2, 8, WIDTH - i - 1, 9), fill=SLATE)
    d.rectangle((x + 1, 0, x + w - 2, 17), fill=INK)
    d.rectangle((x, 1, x + w - 1, 16), fill=INK)
    d.rectangle((x + 2, 2, x + w - 3, 15), fill=NAVY)
    d.rectangle((x + 2, 2, x + 4, 15), fill=color)
    d.rectangle((x + w - 5, 2, x + w - 3, 15), fill=color)
    text(d, x + 13, 5, label)
    save(im, name)


# ------------------------------------------------------------------ campfire
def campfire():
    h, floor, n = 74, 58, 48
    back = sky(WIDTH, h)
    ridge(back, 46, 8, "#173353", "#23507a", [(0.7, 2, 0.15), (0.4, 5, 0.6)], 2)
    for x, s in ((22, 22), (52, 16), (282, 24), (308, 18)):
        tree(back, x, floor, s)
    ground(back, floor, seed=11)
    field = stars(WIDTH, 34, 50, seed=8)
    frames = []
    for f in range(n):
        t = f / n
        im = back.copy()
        draw_stars(im, [s for s in field if back.getpixel((s[0], s[1]))[2] > 60 and back.getpixel((s[0], s[1]))[1] < 80], t)
        fx = 170
        px = im.load()
        reach = 34 + (f // 3 % 3)
        for y in range(floor, floor + 6):  # firelight on the grass
            for x in range(fx - reach, fx + reach):
                r = math.hypot(x - fx, (y - floor) * 4) / reach
                if (1 - r) * 14 > BAYER[y % 4][x % 4]:
                    c = px[x, y]
                    px[x, y] = (min(255, c[0] + 90), min(255, c[1] + 40), c[2], 255)
        d = ImageDraw.Draw(im)
        d.fontmode = "1"
        d.rectangle((fx - 8, floor - 3, fx + 7, floor - 1), fill="#5a3f4d")
        d.rectangle((fx - 8, floor - 3, fx + 7, floor - 3), fill="#8a5f5a")
        big, _ = new(8, 8)
        flame(big, 0, 0, f // 3)
        im.alpha_composite(big.resize((16, 16), Image.NEAREST), (fx - 8, floor - 18))
        for i in range(5):  # sparks
            k = (t * (1 + i % 2) + i * 0.21) % 1
            if k < 0.85:
                im.putpixel((int(fx + 5 * math.sin(k * 7 + i * 2)), int(floor - 18 - k * 26)), rgba(GOLD if k < 0.4 else ORANGE))
        # him, sitting with a laptop
        who, w = new(34, 30)
        b = 1 if f % 24 < 12 else 0
        w.rectangle((6, 23, 20, 27), fill="#5a78a8")
        w.rectangle((18, 20, 21, 27), fill="#5a78a8")
        w.rectangle((19, 26, 23, 28), fill=WHITE)
        paint(who, BODY, 5, 16 + 0)
        paint(who, HEAD_BLINK if f in (20, 21, 22) else HEAD, 6, 6 + b)
        w.rectangle((13, 20, 18, 21), fill=ORANGE)
        w.rectangle((18, 19 + (f // 2) % 2, 19, 20 + (f // 2) % 2), fill="#cf8f60")
        w.rectangle((18, 22, 26, 22), fill=GREY)
        w.line((26, 21, 29, 14), fill=GREY)
        w.line((25, 21, 28, 14), fill=CYAN)
        im.alpha_composite(outline(who), (118, floor - 29))
        # the pixel, asleep by the fire
        im.alpha_composite(block("peek"), (184, floor - 32))
        z = f / n * 2 % 1
        if z < 0.8:
            text(d, 212 + int(3 * math.sin(z * 6)), int(floor - 26 - z * 16), "z", GREY)
        text(d, (WIDTH - 10 * 8) // 2, floor + 5, "GAME SAVED" if f % 24 < 18 else "", WHITE)
        frames.append(im)
    save_anim(frames, "campfire", 90, still=0)


if __name__ == "__main__":
    dialogue()
    buttons()
    inventory()
    sign("sign-quests", "QUEST LOG", GOLD)
    sign("sign-save", "SAVE FILE", CYAN)
    campfire()

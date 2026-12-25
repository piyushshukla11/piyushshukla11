"""The banner: he pushes a pixel, the pixel wakes up and pushes back. A seamless 12 second loop.

update_stats.py calls main() with the live level and quest numbers.
"""

import math
import random

from actors import block, ease, ease_out, heart, hero
from pixel import CYAN, GOLD, GREY, INK, LIME, WHITE, WIDTH, ImageDraw, new, rgba, save_anim, text
from scenery import cloud, draw_stars, ground, moon, ridge, sky, stars, tree

H = 150
MOON = (292, 42)
FLOOR = 122
FRAMES = 240  # 20 a second
START, END = 46, 196  # where the hero stands before and after the push
LINE1, LINE2 = "I PUSH PIXELS", "UNTIL THEY PUSH BACK"
PUSH, WAKE, SHOVE, REST = 10, 86, 116, 150


def backdrop():
    im = sky(WIDTH, H)
    moon(im, MOON[0], MOON[1], 13)
    ridge(im, 98, 15, "#1d2a5e", "#2c3f80", [(0.6, 1, 0.1), (0.35, 3, 0.4), (0.2, 7, 0.8)], 4)
    ridge(im, 109, 9, "#173353", "#23507a", [(0.7, 2, 0.65), (0.4, 5, 0.2)], 2)
    return im


def front(im):
    for x, s in ((14, 23), (301, 26), (274, 15)):
        tree(im, x, FLOOR, s)
    ground(im, FLOOR)
    return im


def positions(f):
    """(hero x, pose, block mood) for a frame."""
    if f < PUSH:
        return START, "idle", "asleep"
    if f < WAKE:
        t = (f - PUSH) / (WAKE - PUSH)
        return START + (END - START) * ease(t), "push", "asleep"
    if f < SHOVE:
        k = f - WAKE
        return END, "strain" if k < 20 else "shoved", "asleep" if k < 6 else "peek" if k < 11 else "awake" if k < 19 else "angry"
    if f < REST:
        return END - (END - START) * ease_out((f - SHOVE) / (REST - SHOVE)), "shoved", "angry"
    if f < REST + 34:
        return START, "dazed" if f < REST + 22 else "idle", "angry" if f < REST + 16 else "awake"
    return START, "idle", "peek" if f < REST + 40 else "asleep"


def dust(im, x, step, direction, amount):
    rnd = random.Random(step // 2)
    for _ in range(amount):
        dx, dy = rnd.randrange(0, 13), rnd.randrange(0, 7)
        X, Y = int(x + direction * dx), FLOOR - 1 - dy
        c = rgba(WHITE if dy < 3 else GREY)
        for i in range(2 if dy < 4 else 1):
            if 0 <= X + i < im.width:
                im.putpixel((X + i, Y), c)


def title(d, s, y, shown, big, fill, low):
    """Centred line; letters drop in one by one, two-tone like a title screen."""
    size = 16 if big else 8
    x0 = (WIDTH - len(s) * size) // 2
    for i, ch in enumerate(s):
        age = shown - i
        if age <= 0 or ch == " ":
            continue
        yy = y - max(0, 4 - int(age * 2))
        for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1), (2, 2), (1, 2)):
            text(d, x0 + i * size + ox, yy + oy, ch, INK, None, big)
        text(d, x0 + i * size, yy, ch, low, None, big)
        if big:  # brighter top half
            clip = d._image.crop((x0 + i * size, yy + 7, x0 + i * size + 16, yy + 16))
            text(d, x0 + i * size, yy, ch, fill, None, big)
            d._image.paste(clip, (x0 + i * size, yy + 7))


def frame(f, back, fore, field, level, done, total):
    t = f / FRAMES
    im = back.copy()
    draw_stars(im, field, t)
    for x, y, w, seed, sway in ((6, 50, 42, 1, 5), (176, 20, 44, 2, -7), (262, 54, 46, 5, 7), (78, 76, 40, 4, 9), (214, 80, 30, 3, -6)):
        cloud(im, int(round(x + sway * math.sin(2 * math.pi * t))), y, w, seed)
    im.alpha_composite(fore)
    d = ImageDraw.Draw(im)
    d.fontmode = "1"
    for i in range(9):  # fireflies
        a = 2 * math.pi * (t * (1 + i % 3) + i * 0.37)
        if math.sin(a * 2 + i) > -0.2:
            im.putpixel((int(24 + i * 34 + 7 * math.sin(a)), int(100 + 9 * math.sin(a + i))), rgba(GOLD))

    hx, pose, mood = positions(f)
    hx = int(round(hx))
    bx = hx + 19
    if pose == "shoved" and f >= SHOVE:
        bx = hx + 15
    im.alpha_composite(block(mood, f // 2), (bx, FLOOR - 32))
    im.alpha_composite(hero(pose, f // 3 if pose in ("push", "shoved") else f // 2), (hx, FLOOR - 32))
    if pose == "push" and PUSH + 6 < f < WAKE - 4:
        dust(im, hx + 3, f, -1, 4)
    if SHOVE <= f < REST - 6:
        dust(im, bx + 28, f, 1, 7)
    if WAKE + 11 <= f < SHOVE:
        text(d, hx + 13, FLOOR - 42 - (1 if f % 4 < 2 else 0), "!", GOLD)
    if REST <= f < REST + 22:  # seeing stars
        for i in range(3):
            a = f / 4 + i * 2.1
            px, py = int(hx + 13 + 9 * math.cos(a)), int(FLOOR - 31 + 3 * math.sin(a))
            d.rectangle((px, py, px + 1, py + 1), fill=GOLD)

    fade = max(0, f - (FRAMES - 8))  # letters leave one by one just before the loop restarts
    title(d, LINE1, 34, min((f - PUSH) / 2.2, 99) if not fade else (8 - fade) * 2, True, WHITE, CYAN)
    title(d, LINE2, 57, (f - SHOVE) / 1.3 if not fade else (8 - fade) * 3, False, GOLD, GOLD)

    text(d, 8, 8, "P1 PIYUSH")
    hurt = SHOVE <= f < FRAMES - 22
    for i in range(3):
        if not (i == 2 and SHOVE <= f < SHOVE + 12 and f % 4 < 2):
            heart(im, 86 + i * 9, 8, full=not (hurt and i == 2))
    text(d, WIDTH - 8 - 8 * 8, 8, "GAME DEV", GOLD)
    text(d, 8, 20, f"QUESTS {done}/{total}", LIME)
    text(d, WIDTH - 8 - 8 * len(f"LV {level}"), 20, f"LV {level}")
    if f % 30 < 20:
        text(d, (WIDTH - 11 * 8) // 2, FLOOR + 14, "PRESS START")
    if SHOVE <= f < SHOVE + 6:  # impact shake
        shifted = im.copy()
        shifted.paste(im, ((-2, 1, 2, -1, 1, 0)[f - SHOVE], 0))
        im = shifted
    return im


def main(level, done, total):
    back = backdrop()
    fore = front(new(WIDTH, H)[0])
    field = [s for s in stars(WIDTH, 84, 95) if math.hypot(s[0] - MOON[0], s[1] - MOON[1]) > 17]
    frames = [frame(f, back, fore, field, level, done, total) for f in range(FRAMES)]
    save_anim(frames, "banner", 50, still=REST + 30)

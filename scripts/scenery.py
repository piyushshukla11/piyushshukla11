"""Night scenery: dithered sky, moon, clouds, ridges, trees and ground."""

import math
import random

from pixel import CYAN, GOLD, GREEN, LIME, WHITE, ImageDraw, new, rgba

BAYER = [[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]
SKY = ["#0b0f2a", "#141b45", "#1f2d68", "#2f4a8f", "#4a6fae"]


def sky(w, h):
    im, _ = new(w, h)
    px = im.load()
    stops = [rgba(c) for c in SKY]
    for y in range(h):
        t = (y / (h - 1)) ** 1.15 * (len(stops) - 1)
        i = min(int(t), len(stops) - 2)
        for x in range(w):
            px[x, y] = stops[i + (1 if (t - i) * 16 > BAYER[y % 4][x % 4] + 0.5 else 0)]
    return im


def stars(w, h, n, seed=3):
    rnd = random.Random(seed)
    return [(rnd.randrange(w), rnd.randrange(h), rnd.random(), rnd.choice((1, 1, 2, 3)), rnd.random() < 0.14) for _ in range(n)]


def draw_stars(im, field, t):
    """t runs 0..1 over the loop; each star twinkles a whole number of times."""
    for x, y, phase, speed, big in field:
        glow = 0.5 + 0.5 * math.sin(2 * math.pi * (t * speed + phase))
        c = WHITE if glow > 0.6 else "#8fa8dc" if glow > 0.25 else "#4b5f9e"
        im.putpixel((x, y), rgba(c))
        if big and glow > 0.55:
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                if 0 <= x + dx < im.width and 0 <= y + dy < im.height:
                    im.putpixel((x + dx, y + dy), rgba("#8fa8dc"))


def moon(im, cx, cy, r):
    px = im.load()
    for y in range(cy - r - 16, cy + r + 17):
        for x in range(cx - r - 16, cx + r + 17):
            if not (0 <= x < im.width and 0 <= y < im.height):
                continue
            d = math.hypot(x - cx, y - cy)
            if d <= r:
                lit = math.hypot(x - cx + 3, y - cy + 3) <= r - 0.5
                px[x, y] = rgba("#fdf6df" if lit else "#d9cfae")
            elif (1 - (d - r) / 16) * 9 > BAYER[y % 4][x % 4] + 1:
                px[x, y] = rgba("#3a5499")
    for ox, oy, cr in ((-4, -3, 2), (3, 2, 3), (-3, 6, 1.5), (5, -6, 1.5)):
        for y in range(-4, 5):
            for x in range(-4, 5):
                if math.hypot(x, y) <= cr:
                    px[cx + ox + x, cy + oy + y] = rgba("#d9cfae")


def cloud(im, x, y, w, seed):
    rnd = random.Random(seed)
    rows = [(0.32, 0.36), (0.18, 0.64), (0.06, 0.86), (0, 1)]
    for j, (a, b) in enumerate(rows):
        a += rnd.uniform(-0.05, 0.05)
        x0, x1 = int(x + a * w), int(x + (a + b) * w)
        for yy in range(2):
            for xx in range(x0, x1):
                if 0 <= xx < im.width and 0 <= y + j * 2 + yy < im.height:
                    top = yy == 0 and (j == 0 or xx < int(x + rows[j - 1][0] * w) or xx >= int(x + sum(rows[j - 1]) * w) - 1)
                    im.putpixel((xx, y + j * 2 + yy), rgba("#a9c3ee" if top else "#5673b5" if j < 2 else "#40599c"))


def ridge(im, base, amp, color, rim, waves, step=2):
    """A rolling hill line built in chunky steps, with a lit top edge."""
    px = im.load()
    for x in range(0, im.width, step):
        h = sum(a * math.sin(2 * math.pi * (x / im.width * f + p)) for a, f, p in waves)
        y0 = int(base - amp * h) // 2 * 2
        for xx in range(x, min(x + step, im.width)):
            for y in range(max(0, y0), im.height):
                px[xx, y] = rgba(rim if y < y0 + 2 else color)


def tree(im, x, base, s):
    """Trunk plus a leafy crown shaded from the moonlit top down, dithered between tones."""
    d = ImageDraw.Draw(im)
    d.rectangle((x - 2, base - s, x + 2, base), fill="#3b2a3d")
    d.rectangle((x - 2, base - s, x - 1, base), fill="#5a3f4d")
    puffs = [(0, -1.6, 0.6), (-0.55, -1.15, 0.5), (0.55, -1.15, 0.5), (0, -0.95, 0.45), (-0.3, -1.45, 0.45), (0.35, -1.5, 0.42)]
    puffs = [(x + cx * s, base + cy * s, r * s) for cx, cy, r in puffs]
    tones = [rgba(c) for c in ("#123a36", "#1d5a50", "#2a8a55", GREEN)]
    inside = lambda X, Y: any(math.hypot(X - cx, Y - cy) <= r for cx, cy, r in puffs)
    for Y in range(int(base - 2.3 * s), int(base - 0.4 * s)):
        for X in range(int(x - 1.2 * s), int(x + 1.2 * s)):
            if not (0 <= X < im.width and 0 <= Y < im.height) or not inside(X, Y):
                continue
            # light: how high this pixel sits in the highest puff that covers it
            light = max((cy + r - Y - 0.35 * (X - cx)) / (2 * r) for cx, cy, r in puffs if math.hypot(X - cx, Y - cy) <= r)
            t = max(0.0, min(0.999, light)) * 3
            i = min(int(t + (BAYER[Y % 4][X % 4] - 7.5) / 20), 3)
            edge = not (inside(X - 1, Y) and inside(X + 1, Y) and inside(X, Y + 1))
            im.putpixel((X, Y), tones[0] if edge else tones[max(i, 0)])


def ground(im, top, seed=5):
    rnd = random.Random(seed)
    px = im.load()
    for x in range(im.width):
        lip = 5 + (x // 4 * 7919 % 3)
        for y in range(top, im.height):
            if y == top:
                c = LIME
            elif y < top + lip:
                c = GREEN if y < top + 3 else "#2a8a55"
            else:
                c = "#4a3350"
            px[x, y] = rgba(c)
    for _ in range(im.width * (im.height - top) // 60):
        x, y = rnd.randrange(im.width - 3), rnd.randrange(top + 9, im.height - 2)
        c = rnd.choice(("#5d4163", "#3a2742", "#3a2742"))
        for i in range(rnd.choice((2, 3))):
            px[x + i, y] = rgba(c)
            px[x + i, y + 1] = rgba(c)
    for _ in range(im.width // 9):  # grass blades and small flowers
        x = rnd.randrange(1, im.width - 1)
        px[x, top - 1] = rgba(LIME)
        if rnd.random() < 0.35:
            px[x, top - 2] = rgba(rnd.choice((GOLD, WHITE, CYAN)))

"""The cast: the hoodie dev, the pixel that pushes back, and the bits of scenery they share."""

from pixel import BLUE, CYAN, DEEP, GOLD, GREY, HOT, INK, ORANGE, RED, WHITE, new, rgba

SKIN, SKIN_DARK = "#cf8f60", "#a3683f"
HAIR, HAIR_LIT = "#2b2036", "#4d3a5e"
JEANS, JEANS_DARK = "#5a78a8", "#3f5583"
C = {"H": HAIR, "h": HAIR_LIT, "S": SKIN, "s": SKIN_DARK, "E": INK, "W": WHITE, "R": ORANGE, "r": RED, "J": JEANS, "j": JEANS_DARK, "w": GREY, "M": "#7a2c3c"}

HEAD = [
    "...HHHHH.H..",
    "..HhhHHHHH..",
    ".HhHHHHHHHH.",
    ".HHHHHHHHHH.",
    ".HHHHSHSSSS.",
    ".HHSSSSSSSS.",
    ".HsSSSESSES.",
    "..SSSSESSES.",
    "..sSSSSSSSS.",
    "...sssssss..",
]
HEAD_BLINK = [r.replace("E", "S") for r in HEAD]
HEAD_BLINK[7] = "..SSSEESEE.."
HEAD_SHOCK = HEAD[:5] + [
    ".HHSSWESWES.",
    ".HsSSWESWES.",
    "..SSSSSSSSS.",
    "..sSSSSMMSS.",
    "...sssssss..",
]
BODY = [
    "..rrRRRRR..",
    ".rrRRRRRRR.",
    ".rRRRRRRRR.",
    ".rRRRRRRRR.",
    ".rRRRRRRRR.",
    ".rrRRRRRRr.",
    "..rrrrrrr..",
]


def paint(im, rows, x, y):
    for j, row in enumerate(rows):
        for i, ch in enumerate(row):
            if ch in C and 0 <= x + i < im.width and 0 <= y + j < im.height:
                im.putpixel((x + i, y + j), rgba(C[ch]))


def outline(im, color=INK):
    """A one-pixel dark line around a sprite, so it reads on any background."""
    src = im.load()
    out = im.copy()
    dst = out.load()
    for y in range(im.height):
        for x in range(im.width):
            if src[x, y][3]:
                continue
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                if 0 <= x + dx < im.width and 0 <= y + dy < im.height and src[x + dx, y + dy][3]:
                    dst[x, y] = rgba(color)
                    break
    return out


def leg(d, x, y, length, front):
    d.rectangle((x, y, x + 2, y + length - 1), fill=JEANS if front else JEANS_DARK)
    d.rectangle((x, y + length, x + 3, y + length + 1), fill=WHITE if front else GREY)


def hero(pose, step=0):
    """32x32 sprite, feet on the bottom row, facing right. Poses: idle, push, strain, shoved, dazed."""
    im, d = new(32, 32)
    x, top = 6, 7
    if pose == "push":
        k = step % 4
        bob = 1 if k in (1, 3) else 0
        back, fwd = [(0, 5), (2, 4), (5, 5), (3, 4)][k], [(6, 4), (4, 5), (1, 4), (3, 5)][k]
        leg(d, x + back[0], 30 - back[1] - 1, back[1] - 0, False)
        leg(d, x + fwd[0], 30 - fwd[1] - 1, fwd[1] - 0, True)
        d.rectangle((x + 1, 23, x + 8, 25), fill=JEANS_DARK)
        paint(im, BODY, x + 1, top + 10 - 1 + bob)
        paint(im, HEAD, x + 3, top - 1 + bob)
        d.rectangle((x + 8, top + 12 + bob, x + 15, top + 14 + bob), fill=ORANGE)
        d.rectangle((x + 8, top + 14 + bob, x + 15, top + 14 + bob), fill=RED)
        d.rectangle((x + 16, top + 11 + bob, x + 17, top + 14 + bob), fill=SKIN)
    elif pose == "strain":
        j = step % 2
        leg(d, x - 1, 25, 5, False)
        leg(d, x + 5, 25, 5, True)
        d.rectangle((x + 1, 23, x + 8, 25), fill=JEANS_DARK)
        paint(im, BODY, x + 1 + j, top + 10)
        paint(im, HEAD_BLINK, x + 4 + j, top + 1)
        d.rectangle((x + 8, top + 13, x + 15, top + 15), fill=ORANGE)
        d.rectangle((x + 8, top + 15, x + 15, top + 15), fill=RED)
        d.rectangle((x + 16, top + 12, x + 17, top + 15), fill=SKIN)
    elif pose == "shoved":
        j = step % 2
        leg(d, x + 7, 25, 5, False)
        leg(d, x + 11, 24 + j, 5, True)
        d.rectangle((x + 5, 22, x + 12, 25), fill=JEANS_DARK)
        paint(im, BODY, x + 3, top + 9)
        paint(im, HEAD_SHOCK, x, top - 1 + j)
        d.rectangle((x + 11, top + 10 - j, x + 15, top + 12 - j), fill=ORANGE)
        d.rectangle((x + 15, top + 7 - j, x + 17, top + 11 - j), fill=ORANGE)
        d.rectangle((x + 15, top + 4 - j, x + 17, top + 6 - j), fill=SKIN)
        d.rectangle((x - 1, top + 8 + j, x + 3, top + 10 + j), fill=RED)
        d.rectangle((x - 3, top + 7 + j, x - 2, top + 9 + j), fill=SKIN)
    else:
        blink = pose == "dazed" or step % 20 == 0
        b = (step // 8) % 2
        leg(d, x + 2, 25, 5, False)
        leg(d, x + 6, 25, 5, True)
        paint(im, BODY, x + 1, top + 10 + b)
        paint(im, HEAD_BLINK if blink else HEAD, x + 1, top + b)
        d.rectangle((x + 5, top + 12 + b, x + 7, top + 16), fill=RED)
        d.rectangle((x + 5, top + 17, x + 7, top + 18), fill=SKIN)
    return outline(im)


def block(mood="asleep", step=0):
    """32x32 sprite of the pixel, standing on the bottom row. Moods: asleep, peek, awake, angry."""
    im, d = new(32, 32)
    legs = 4 if mood == "angry" else 0
    x, y = 5, 32 - 22 - legs - (step % 2 if legs else 0)
    if legs:
        a, b = (0, 2) if step % 4 < 2 else (2, 0)
        for lx, lift in ((x + 4, a), (x + 14, b)):
            d.rectangle((lx, y + 22, lx + 2, 30 - lift), fill=DEEP)
            d.rectangle((lx - 1, 30 - lift, lx + 2, 31 - lift), fill=INK)
    d.rectangle((x, y, x + 21, y + 21), fill=INK)
    d.rectangle((x + 1, y + 1, x + 20, y + 20), fill=BLUE)
    d.rectangle((x + 1, y + 1, x + 20, y + 2), fill=CYAN)
    d.rectangle((x + 1, y + 1, x + 2, y + 20), fill=CYAN)
    d.rectangle((x + 2, y + 19, x + 20, y + 20), fill=DEEP)
    d.rectangle((x + 19, y + 2, x + 20, y + 20), fill=DEEP)
    d.rectangle((x + 4, y + 4, x + 6, y + 5), fill=WHITE)
    if mood == "asleep":
        return im
    for ex in (x + 5, x + 12):
        if mood == "peek":
            d.rectangle((ex, y + 10, ex + 4, y + 10), fill=INK)
            continue
        d.rectangle((ex, y + 7, ex + 4, y + 12), fill=WHITE)
        d.rectangle((ex, y + 9, ex + 1, y + 11), fill=INK)
    if mood == "angry":
        for k in range(5):
            d.point((x + 5 + k, y + 5 + k // 2), fill=INK)
            d.point((x + 5 + k, y + 6 + k // 2), fill=INK)
            d.point((x + 16 - k, y + 5 + k // 2), fill=INK)
            d.point((x + 16 - k, y + 6 + k // 2), fill=INK)
        d.rectangle((x + 7, y + 15, x + 14, y + 16), fill=INK)
        d.rectangle((x + 8, y + 15, x + 9, y + 15), fill=WHITE)
        d.rectangle((x + 12, y + 15, x + 13, y + 15), fill=WHITE)
    return im


HEART = [".XX.XX.", "XoXXXXX", "XXXXXXX", ".XXXXX.", "..XXX..", "...X..."]


def heart(im, x, y, full=True):
    for j, row in enumerate(HEART):
        for i, ch in enumerate(row):
            if ch != ".":
                im.putpixel((x + i, y + j), rgba((WHITE if ch == "o" else HOT) if full else "#2b3056"))


FLAMES = [
    ["...Y....", "..YY.Y..", ".YYOYY..", ".YOOOYY.", "YOOROOY.", "YOORROOY", ".OORROO.", "..OOOO.."],
    ["....Y...", ".Y.YY...", ".YYYOY..", "YYOOOYY.", "YOOROOY.", "YOORROOY", ".OORROO.", "..OOOO.."],
    ["..Y.....", "..YY..Y.", ".YYYOYY.", ".YOOOOY.", ".YOROOYY", "YOORROOY", ".OORROO.", "..OOOO.."],
]


def flame(im, x, y, step):
    colors = {"Y": GOLD, "O": ORANGE, "R": HOT}
    for j, row in enumerate(FLAMES[step % 3]):
        for i, ch in enumerate(row):
            if ch in colors:
                im.putpixel((x + i, y + j), rgba(colors[ch]))


def ease(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def ease_out(t):
    return 1 - (1 - max(0.0, min(1.0, t))) ** 3

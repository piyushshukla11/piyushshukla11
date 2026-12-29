#!/usr/bin/env python3
"""Refreshes everything live on the profile: banner, pull request counters, quest log and save file.

Runs daily in Actions. Pull requests are found automatically: a new one in any repository listed in
ENGINES becomes a quest, and the part between the quest markers in README.md is rewritten to match.
The newest quests are always visible; clicking a repository's counter opens all of its quests.
"""

import html
import json
import os
import re
import sys
import urllib.request

import make_banner
from actors import heart, hero
from pixel import BLUE, CYAN, DEEP, GAME, GOLD, GREEN, GREY, INK, LIME, ROOT, SLATE, SLOT, WHITE, WIDTH, new, save, text, window

USERNAME = "piyushshukla11"
ENGINES = [
    # repository, shown as, short name for the image files
    ("godotengine/godot", "GODOT", "godot"),
    ("MovingBlocks/Terasology", "TERASOLOGY", "terasology"),
]
# Nicer wording for some quests. Any pull request not listed here uses its own title, shortened.
TITLES = {
    ("godot", 126486): "Fixed failing Android builds",
    ("godot", 126819): "Fix backspace in Android fields",
    ("godot", 127006): "Fix emoji input on Android",
    ("terasology", 5419): "Fixed entity links after loading",
    ("terasology", 5420): "Fixed errors when Discord is off",
    ("terasology", 5421): "Fix chunk order for new regions",
    ("terasology", 5422): "Load the nearest chunks first",
}
MAX_QUESTS = 5  # the newest ones; the counters still count them all and open the full lists
MAX_CHARS = 34  # what fits on a quest line
PER_LEVEL = 100  # one contribution = 1 XP
README = ROOT / "README.md"
RECORD = ROOT / "assets" / "best-streak.txt"
LABELS = {  # what a quest says for each state of its pull request
    "MERGED": ("COMPLETE", LIME),
    "APPROVED": ("APPROVED", BLUE),
    "OPEN": ("ACTIVE", GOLD),
}
START, END = "<!-- quests:start -->", "<!-- quests:end -->"


def query():
    searches = "\n".join(
        f"""{state}{i}: search(type: ISSUE, first: 100, query: "repo:{repo} author:{USERNAME} type:pr is:{state} sort:created-desc") {{
          issueCount nodes {{ ... on PullRequest {{ number title state url createdAt reviewDecision milestone {{ title }} }} }}
        }}"""
        for i, (repo, _, _) in enumerate(ENGINES)
        for state in ("merged", "open")
    )
    return f"""{{
      user(login: "{USERNAME}") {{
        pullRequests(states: MERGED) {{ totalCount }}
        contributionsCollection {{ contributionCalendar {{
          totalContributions weeks {{ contributionDays {{ date contributionCount }} }}
        }} }}
      }}
      {searches}
    }}"""


def fetch(token):
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": query()}).encode(),
        headers={"Authorization": f"Bearer {token}", "User-Agent": "profile-stats"},
    )
    with urllib.request.urlopen(req, timeout=20) as resp:
        body = json.load(resp)
    if body.get("errors"):
        raise RuntimeError(body["errors"])
    return body["data"]


def streaks(days):
    """(current, longest) runs of days with contributions. The last day is today: empty, it doesn't end a streak yet."""
    longest = run = 0
    for _, count in days:
        run = run + 1 if count else 0
        longest = max(longest, run)
    if days and days[-1][1] == 0:
        days = days[:-1]
    current = 0
    for _, count in reversed(days):
        if not count:
            break
        current += 1
    return current, longest


def record(longest):
    """The best streak ever seen. GitHub only returns one year, and it moves contributions made around
    midnight between days from one request to the next, so the best is kept in a file."""
    best = max(longest, int(RECORD.read_text()) if RECORD.exists() else 0)
    RECORD.write_text(f"{best}\n")
    return best


def shorten(title):
    """'fix(world): sort chunks by distance (#5361)' -> 'Sort chunks by distance'"""
    t = re.sub(r"^\w+(\([^)]*\))?!?:\s*", "", title)
    t = re.sub(r"\s*\(#\d+\)\s*$", "", t)
    t = " ".join(re.sub(r"[^ -~]", "", t).split())  # the pixel font only covers plain characters
    t = t[:1].upper() + t[1:]
    if len(t) > MAX_CHARS:
        t = t[: MAX_CHARS - 1].rsplit(" ", 1)[0].rstrip(" ,.:;-") + ".."
    return t


def find_quests(data):
    """Every merged and open pull request, grouped by engine, oldest first."""
    found = []
    for i, (_, engine, short) in enumerate(ENGINES):
        prs = {pr["number"]: pr for state in ("merged", "open") for pr in data[f"{state}{i}"]["nodes"]}
        for number, pr in sorted(prs.items()):
            found.append({
                "short": short,
                "image": f"quest-{short}-{number}",
                "engine": engine,
                "number": number,
                "what": TITLES.get((short, number)) or shorten(pr["title"]),
                "state": "APPROVED" if pr["state"] == "OPEN" and pr["reviewDecision"] == "APPROVED" else pr["state"],
                "milestone": shorten((pr["milestone"] or {}).get("title", "")),
                "url": pr["url"],
                "created": pr["createdAt"],
            })
    return found


def newest(quests):
    """The newest MAX_QUESTS, in the order they came in."""
    keep = sorted(quests, key=lambda q: q["created"], reverse=True)[:MAX_QUESTS]
    return [q for q in quests if q in keep]


def rows(quests):
    lines = []
    for q in quests:
        alt = f"{q['engine'].title()} #{q['number']}: {q['what']} ({LABELS[q['state']][0].lower()}"
        alt += f", milestone {q['milestone']})" if q["milestone"] else ")"
        lines.append(f'  <a href="{html.escape(q["url"])}"><img src="./assets/game/{q["image"]}.png" alt="{html.escape(alt)}" width="100%"></a>')
    return "\n".join(lines)


def write_readme(quests):
    page = README.read_text(encoding="utf-8")
    if page.count(START) != 1 or page.count(END) != 1:
        raise RuntimeError("quest markers missing from README.md")
    # GitHub turns a plain image into a link to its file, which would swallow the click. Inside <picture> it doesn't.
    banners = "\n".join(
        f'<details>\n<summary><picture><img src="./assets/game/count-{short}.png" '
        f'alt="{engine.title()} pull requests: merged and open, counted daily. Click to see all of them." width="94%"></picture></summary>\n'
        f'<p>\n{rows([q for q in quests if q["short"] == short])}\n</p>\n</details>'
        for _, engine, short in ENGINES
    )
    head, rest = page.split(START)
    tail = rest.split(END)[1]
    README.write_text(f"{head}{START}\n{banners}\n<br>\n<p>\n{rows(newest(quests))}\n</p>\n{END}{tail}", encoding="utf-8")


def quest(name, engine, number, what, state, milestone=""):
    label, color = LABELS[state]
    height = 48 if milestone else 36
    im, d = new(WIDTH, height)
    window(d, 0, 0, WIDTH, height)
    top = (height - 18) // 2
    d.rectangle((9, top, 26, top + 17), fill=INK)
    d.rectangle((10, top + 1, 25, top + 16), fill=SLOT)
    if state in ("MERGED", "APPROVED"):
        dark = GREEN if state == "MERGED" else DEEP
        for k in range(4):
            d.rectangle((13 + k, top + 8 + k, 14 + k, top + 9 + k), fill=dark)
        for k in range(6):
            d.rectangle((16 + k, top + 11 - k, 17 + k, top + 12 - k), fill=color)
    else:
        d.rectangle((16, top + 3, 19, top + 10), fill=color)
        d.rectangle((16, top + 12, 19, top + 14), fill=color)
    text(d, 34, 8, engine, WHITE)
    text(d, 34 + len(engine) * 8 + 8, 8, f"#{number}", GREY)
    text(d, WIDTH - 10 - len(label) * 8, 8, label, color)
    text(d, 34, 21, what, CYAN)
    if milestone:
        text(d, 34, 33, "MILESTONE", GREY)
        text(d, 34 + 10 * 8, 33, milestone, WHITE)
    save(im, name)


def counter(name, engine, merged, opened):
    im, d = new(WIDTH, 44)
    window(d, 0, 0, WIDTH, 44)
    text(d, 10, 9, engine, WHITE, big=True)
    text(d, 10, 29, "CLICK FOR ALL PRS", GREY)
    for x, value, label, color in ((176, merged, "MERGED", LIME), (245, opened, "OPEN", GOLD)):
        d.rectangle((x, 6, x + 66, 37), fill=INK)
        d.rectangle((x + 1, 7, x + 65, 36), fill=SLOT)
        digits = f"{value:02}"
        text(d, x + 1 + (66 - len(digits) * 16) // 2, 9, digits, color, big=True)
        text(d, x + 1 + (66 - len(label) * 8) // 2, 27, label, GREY)
    save(im, name)


def save_file(total, merged, current, longest):
    level, xp = divmod(total, PER_LEVEL)
    im, d = new(WIDTH, 70)
    window(d, 0, 0, WIDTH, 70)
    d.rectangle((9, 9, 46, 60), fill=INK)
    d.rectangle((10, 10, 45, 59), fill=SLOT)
    im.alpha_composite(hero("idle", 1), (13, 14))
    for i in range(3):
        heart(im, 15 + i * 9, 50)
    text(d, 54, 10, "PIYUSH", WHITE)
    text(d, WIDTH - 10 - 8 * len(f"LV {level}"), 10, f"LV {level}", GOLD)
    d.rectangle((54, 22, 309, 30), fill=INK)
    d.rectangle((55, 23, 308, 29), fill=SLOT)
    if xp:
        end = 55 + round(253 * xp / PER_LEVEL)
        d.rectangle((55, 23, end, 29), fill=GREEN)
        d.rectangle((55, 23, end, 24), fill=LIME)
    for x in range(55 + 25, 308, 25):
        d.line((x, 23, x, 29), fill=INK)
    rows = [("CONTRIBS", f"{total:,}"), ("STREAK", str(current)), ("MERGED PRS", f"{merged:,}"), ("BEST STREAK", str(longest))]
    for i, (label, value) in enumerate(rows):
        x, y = 54 + i % 2 * 134, 38 + i // 2 * 13
        text(d, x, y, label, GREY)
        text(d, x + 122 - 8 * len(value), y, value, WHITE)
    d.line((181, 37, 181, 58), fill=SLATE)
    save(im, "save-file")


def main():
    token = os.environ.get("GITHUB_TOKEN")
    if not token:
        sys.exit("GITHUB_TOKEN is not set")
    data = fetch(token)  # if this fails the job stops and yesterday's images stay up
    quests = find_quests(data)
    for q in quests:
        quest(q["image"], q["engine"], q["number"], q["what"], q["state"], q["milestone"])
    keep = {f"{q['image']}.png" for q in quests}
    for old in GAME.glob("quest-*.png"):
        if old.name not in keep:
            old.unlink()
    write_readme(quests)
    done = active = 0
    for i, (repo, engine, short) in enumerate(ENGINES):
        merged, opened = data[f"merged{i}"]["issueCount"], data[f"open{i}"]["issueCount"]
        counter(f"count-{short}", engine, merged, opened)
        done, active = done + merged, active + opened
        print(f"{repo}: merged={merged} open={opened}")
    calendar = data["user"]["contributionsCollection"]["contributionCalendar"]
    days = [(d["date"], d["contributionCount"]) for w in calendar["weeks"] for d in w["contributionDays"]]
    current, longest = streaks(days)
    longest = record(longest)
    merged = data["user"]["pullRequests"]["totalCount"]
    save_file(calendar["totalContributions"], merged, current, longest)
    make_banner.main(calendar["totalContributions"] // PER_LEVEL, done, done + active)
    print(f"contributions={calendar['totalContributions']} merged={merged} streak={current} best={longest}")


if __name__ == "__main__":
    main()

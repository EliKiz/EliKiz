"""Build the images used by the profile README.

    python tools/build.py static                       # header, stack, experience, projects, contacts
    python tools/build.py activity --login EliKiz      # activity card from the GitHub API (needs GH_TOKEN)
    python tools/build.py activity --sample data.json  # activity card from saved data

Everything is written to assets/. Edit the CONTENT block below to change text.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import math
import os
import sys
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from glass import (GLYPH, HAIRLINE, LANG_SHADES, LEVELS, TEXT, TEXT2, TEXT3,  # noqa: E402
                   Doc, glyph_svg, text_width)

ASSETS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets")
W = 880

# ==========================================================================
# CONTENT
# ==========================================================================

NAME = "Ilya Knyazev"
ROLE = "Full-Stack AI Engineer"
TAGLINE = "Beyond the interface."
SUBLINE = "Software Engineering · Intelligent Systems"

# (category, [(label, glyph)])
STACK = [
    ("AI engineering", [("LLM agents", "agents"), ("RAG", "rag"), ("Tool calling", "tools"),
                        ("Orchestration", "orchestration"), ("LLM evals", "evals"), ("Langfuse", "langfuse")]),
    ("Languages", [("Python", "python"), ("TypeScript", "typescript"), ("Go", "go"),
                   ("JavaScript", "javascript"), ("SQL", "database")]),
    ("Frontend", [("React", "react"), ("Next.js", "nextdotjs"), ("MobX", "mobx"),
                  ("Redux", "redux"), ("TanStack Query", "tanstack")]),
    ("Backend and data", [("Node.js", "nodedotjs"), ("GraphQL", "graphql"), ("WebSockets", "websocket"),
                          ("PostgreSQL", "postgresql"), ("Redis", "redis")]),
    ("Delivery", [("Docker", "docker"), ("CI/CD", "githubactions"), ("Sentry", "sentry"), ("Git", "git")]),
]

# (period, company, role, position on the track 0..1, current)
EXPERIENCE = [
    ("2019 – 2021", "World Chess | ARENA", "Front End Engineer", 0.0, False),
    ("2021 – 2025", "Veles Finance", "Full-Stack Software Engineer", 0.31, False),
    ("2025 – now", "Salmon Bank", "Full-stack Engineer, AI copilot", 0.74, True),
]

CONTACTS = {"telegram": ("Telegram", "telegram"), "linkedin": ("LinkedIn", "linkedin"), "email": ("Email", "mail")}


def save(name: str, svg: str) -> None:
    os.makedirs(ASSETS, exist_ok=True)
    with open(os.path.join(ASSETS, name), "w", encoding="utf-8") as fh:
        fh.write(svg)
    print(f"  {name:24s} {len(svg) / 1024:6.1f} KB")


# ==========================================================================
# Header: the banner
# ==========================================================================

def header() -> str:
    d = Doc(W, 220, "hd", f"{NAME}. {TAGLINE} {SUBLINE}", seed=4, radius=18)
    d.landscape(horizon=0.6, glow_x=0.80, amp=1.1, lines=(470, 4, 430, 70), glow=0.8)
    d.text(W - 44, 104, TAGLINE, 38, 300, TEXT, anchor="end", tracking=-0.01)
    d.text(W - 46, 136, SUBLINE, 14, 400, TEXT2, anchor="end", tracking=0.02)
    d.text(44, 182, NAME, 15, 500, TEXT)
    d.text(44, 202, ROLE, 12, 400, TEXT3, tracking=0.02)
    return d.render()


# ==========================================================================
# Stack
# ==========================================================================

def stack() -> str:
    row_h, pad = 50, 8
    panel_h = pad * 2 + row_h * len(STACK)
    d = Doc(W, panel_h + 40, "st", "Tech stack", seed=8)
    d.landscape(horizon=0.55, glow_x=0.15, amp=1.4)
    px, pw = 20, W - 40
    d.glass(px, 20, pw, panel_h)

    x_items, right = 212, px + pw - 28
    for r, (category, items) in enumerate(STACK):
        cy = 20 + pad + r * row_h + row_h / 2
        if r:
            d.hairline(48, cy - row_h / 2, right, cy - row_h / 2)
        d.text(48, cy + 4.5, category, 13, 500, TEXT3)
        widths = [18 + 9 + text_width(label, 13, 400) for label, _ in items]
        gap = min(34.0, (right - x_items - sum(widths)) / max(1, len(items) - 1))
        x = x_items
        for (label, glyph), wdt in zip(items, widths):
            d.parts.append(glyph_svg(glyph, x, cy - 9, 18, GLYPH))
            d.text(x + 27, cy + 4.5, label, 13, 400, TEXT)
            x += wdt + gap
    return d.render()


# ==========================================================================
# Experience
# ==========================================================================

def experience() -> str:
    d = Doc(W, 196, "ex", "Experience: World Chess | ARENA, Veles Finance, Salmon Bank", seed=12)
    d.landscape(horizon=0.5, glow_x=0.85, amp=1.2)
    d.glass(20, 20, W - 40, 156)
    x0, x1, ty = 56, 824, 90
    d.parts.append(
        f'<path d="M{x0} {ty}H{x1}" stroke="#fff" stroke-opacity="0.22"/>'
    )
    for period, company, role, pos, current in EXPERIENCE:
        x = x0 + (x1 - x0) * pos
        if current:
            d.parts.append(f'<circle cx="{x:.1f}" cy="{ty}" r="10" fill="#fff" fill-opacity="0.10"/>'
                           f'<circle cx="{x:.1f}" cy="{ty}" r="4.5" fill="{TEXT}"/>')
        else:
            d.parts.append(f'<circle cx="{x:.1f}" cy="{ty}" r="4" fill="#1B2230" stroke="{TEXT2}" stroke-width="1.2"/>')
        d.text(x, 66, period, 12, 400, TEXT3, tracking=0.02)
        d.text(x, 124, company, 16, 500, TEXT)
        d.text(x, 146, role, 12.5, 400, TEXT2)
    return d.render()


# ==========================================================================
# Projects placeholder
# ==========================================================================

# (file, title, subtitle, company, period, link, [features], [(stack label, glyph)])
PROJECTS = [
    ("salmon", "Branch App and QMS",
     "AI-first platform for bank branches: onboarding, operations, queues and an AI copilot.",
     "Salmon Bank", "2025 – now", None,
     ["Customer onboarding, KYC and product origination",
      "Maker-checker with RBAC, idempotency and audit trail",
      "QMS in Go: real-time queues and priority assignment",
      "AI copilot: LLM agents, RAG and tool calling"],
     [("Go", "go"), ("Python", "python"), ("TypeScript", "typescript"), ("Next.js", "nextdotjs"),
      ("PostgreSQL", "postgresql"), ("Redis", "redis"), ("SSE", "sse"), ("Langfuse", "langfuse")]),
    ("veles", "Automated trading bots",
     "Trading bots and the web platform traders use to run them.",
     "Veles Finance", "2021 – 2025", None,
     ["Trading logic in Python on exchange APIs",
      "React and Next.js UI over REST and GraphQL",
      "Pages 35% faster with server-side data fetching",
      "40% fewer undetected production bugs with Sentry"],
     [("Python", "python"), ("TypeScript", "typescript"), ("React", "react"), ("Next.js", "nextdotjs"),
      ("GraphQL", "graphql"), ("Sentry", "sentry")]),
    ("arena", "World Chess ARENA",
     "Real-time online chess platform: live games, game engine sync, mobile play.",
     "World Chess", "2019 – 2021", "worldchess.com",
     ["Frontend and game engine linked over WebSockets",
      "25% lower input latency in live games",
      "Up to 43% fewer re-renders with React and MobX",
      "18% longer sessions on mobile and tablet"],
     [("React", "react"), ("MobX", "mobx"), ("WebSockets", "websocket"), ("JavaScript", "javascript")]),
]


def project(key: str) -> str:
    _, title, subtitle, company, period, link, features, stack_items = next(p for p in PROJECTS if p[0] == key)
    H = 244
    d = Doc(W, H, f"p{key[:2]}", f"{title}. {subtitle}", seed=sum(map(ord, key)))
    d.landscape(horizon=0.55, glow_x=0.82, amp=1.2)
    d.glass(20, 20, W - 40, H - 40)

    left, right = 48, W - 48
    d.text(left, 64, title, 22, 300, TEXT, tracking=-0.01)
    d.text(left, 88, subtitle, 12.5, 400, TEXT2)
    d.text(right, 62, company, 13, 500, TEXT, anchor="end")
    if link:
        lw = text_width(link, 12, 400)
        d.text(right - 18, 86, link, 12, 400, TEXT2, anchor="end")
        d.parts.append(glyph_svg("external", right - 12, 76.5, 12, TEXT2))
        d.text(right - 18 - lw - 14, 86, period, 12, 400, TEXT3, anchor="end")
    else:
        d.text(right, 86, period, 12, 400, TEXT3, anchor="end")
    assert text_width(subtitle, 12.5) < 560, subtitle

    d.hairline(left, 108, right, 108)
    col = (right - left) / 2
    for i, item in enumerate(features):
        x = left + (i % 2) * col
        y = 136 + (i // 2) * 26
        assert text_width(item, 13) < col - 30, item
        d.parts.append(f'<circle cx="{x + 3:.1f}" cy="{y - 4.5}" r="2.2" fill="{TEXT3}"/>')
        d.text(x + 14, y, item, 13, 400, TEXT)

    d.hairline(left, 178, right, 178)
    x = left
    for label, glyph in stack_items:
        d.parts.append(glyph_svg(glyph, x, 192, 14, TEXT2))
        d.text(x + 20, 203.5, label, 12, 400, TEXT2)
        x += 20 + text_width(label, 12) + 22
    assert x < right + 22, (key, x)
    return d.render()


# ==========================================================================
# Contact buttons
# ==========================================================================

def contact(key: str) -> str:
    label, glyph = CONTACTS[key]
    h = 40
    w = int(round(16 + 16 + 10 + text_width(label, 13, 500) + 18))
    d = Doc(w, h, f"c{key[:2]}", label, radius=h // 2)
    d.parts.append(
        f'<rect width="{w}" height="{h}" rx="{h / 2}" fill="#1D2431"/>'
        f'<rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="{(h - 1) / 2}" fill="none" stroke="#fff" stroke-opacity="0.18"/>'
        + glyph_svg(glyph, 16, 12, 16, TEXT)
    )
    d.text(42, 24.5, label, 13, 500, TEXT)
    return d.render()


# ==========================================================================
# Activity (GitHub GraphQL API)
# ==========================================================================

def _graphql(query: str, variables: dict, token: str) -> dict:
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": query, "variables": variables}).encode(),
        headers={"Authorization": f"bearer {token}", "Content-Type": "application/json",
                 "User-Agent": "profile-activity-card"},
    )
    with urllib.request.urlopen(req, timeout=60) as resp:
        payload = json.load(resp)
    if payload.get("errors"):
        raise RuntimeError(json.dumps(payload["errors"])[:800])
    return payload["data"]


def fetch_activity(login: str, token: str) -> dict:
    base = _graphql(
        """query($login:String!){ user(login:$login){
             contributionsCollection{ contributionYears
               contributionCalendar{ totalContributions weeks{ contributionDays{ date contributionCount } } } }
             repositories(first:100, ownerAffiliations:OWNER, isFork:false){ totalCount
               nodes{ languages(first:10, orderBy:{field:SIZE, direction:DESC}){ edges{ size node{ name } } } } }
           } }""",
        {"login": login}, token)["user"]

    years = base["contributionsCollection"]["contributionYears"]
    fields = " ".join(
        f'y{y}: contributionsCollection(from:"{y}-01-01T00:00:00Z", to:"{y}-12-31T23:59:59Z"){{'
        f" totalCommitContributions totalPullRequestContributions"
        f" contributionCalendar{{ totalContributions weeks{{ contributionDays{{ date contributionCount }} }} }} }}"
        for y in years
    )
    per_year = _graphql(f"query($login:String!){{ user(login:$login){{ {fields} }} }}",
                        {"login": login}, token)["user"] if years else {}

    def weeks_of(cal):
        return [[(day["date"], day["contributionCount"]) for day in w["contributionDays"]] for w in cal["weeks"]]

    cal = base["contributionsCollection"]["contributionCalendar"]
    label, weeks = "Contributions in the last year", weeks_of(cal)
    if cal["totalContributions"] == 0:
        # Nothing in the last 12 months: show the latest year that has activity.
        for y in sorted(years, reverse=True):
            yc = per_year[f"y{y}"]["contributionCalendar"]
            if yc["totalContributions"]:
                label, weeks = f"Contributions in {y}", weeks_of(yc)
                break

    langs: dict[str, int] = {}
    for repo in base["repositories"]["nodes"]:
        for edge in repo["languages"]["edges"]:
            langs[edge["node"]["name"]] = langs.get(edge["node"]["name"], 0) + edge["size"]

    return {
        "label": label,
        "weeks": weeks,
        "contributions": sum(v["contributionCalendar"]["totalContributions"] for v in per_year.values()),
        "commits": sum(v["totalCommitContributions"] for v in per_year.values()),
        "pull_requests": sum(v["totalPullRequestContributions"] for v in per_year.values()),
        "repositories": base["repositories"]["totalCount"],
        "languages": sorted(([n, s] for n, s in langs.items()), key=lambda kv: -kv[1]),
    }


def _fmt(n: int) -> str:
    return f"{n / 1000:.1f}k" if n >= 10000 else f"{n:,}".replace(",", " ")


def activity(data: dict) -> str:
    H = 312
    d = Doc(W, H, "ac", "GitHub activity", seed=17)
    d.landscape(horizon=0.6, glow_x=0.7, amp=1.4)
    d.glass(20, 20, W - 40, H - 40)

    # Calendar
    weeks = data["weeks"][-53:]
    total = sum(c for w in weeks for _, c in w)
    ox, oy, cell, g = 48, 76, 8, 2.2
    grid_w = 53 * (cell + g) - g
    d.text(ox, 56, data["label"], 12.5, 500, TEXT2)
    d.text(ox + grid_w, 56, f"{_fmt(total)} total", 12, 400, TEXT3, anchor="end")
    peak = max([c for w in weeks for _, c in w] + [1])
    first_offset = 7 - len(weeks[0]) if weeks else 0
    seen = set()
    for wi, week in enumerate(weeks):
        for di, (_, count) in enumerate(week):
            row = di + (first_offset if wi == 0 else 0)
            lvl = 0 if count == 0 else min(4, int(math.ceil(count / peak * 4)))
            d.parts.append(f'<rect x="{ox + wi * (cell + g):.1f}" y="{oy + row * (cell + g):.1f}" width="{cell}" '
                           f'height="{cell}" rx="1.5" fill="{LEVELS[lvl]}"/>')
        day = dt.date.fromisoformat(week[0][0])
        if day.day <= 7 and (day.year, day.month) not in seen and wi < len(weeks) - 2:
            seen.add((day.year, day.month))
            d.text(ox + wi * (cell + g), oy + 7 * (cell + g) + 14, day.strftime("%b"), 10.5, 400, TEXT3)

    # Totals
    vx = ox + grid_w + 28
    d.parts.append(f'<path d="M{vx:.1f} 44V{oy + 7 * (cell + g) + 18:.1f}" stroke="{HAIRLINE}"/>')
    tiles = [("Contributions", data["contributions"]), ("Commits", data["commits"]),
             ("Pull requests", data["pull_requests"]), ("Repositories", data["repositories"])]
    cw = (W - 48 - vx - 24) / 2
    for i, (label, value) in enumerate(tiles):
        x = vx + 24 + (i % 2) * cw
        y = 74 + (i // 2) * 62
        d.text(x, y, _fmt(value), 28, 300, TEXT, tracking=-0.02)
        d.text(x, y + 20, label, 11.5, 400, TEXT3, tracking=0.02)

    # Languages
    ly = 206
    d.hairline(48, ly - 16, W - 48, ly - 16)
    d.text(48, ly + 12, "Languages", 12.5, 500, TEXT2)
    langs = data["languages"]
    size = sum(s for _, s in langs) or 1
    top = langs[:6] + ([["Other", sum(s for _, s in langs[6:])]] if len(langs) > 6 else [])
    bx, bw, by = 48, W - 96, ly + 26
    if not langs:
        d.parts.append(f'<rect x="{bx}" y="{by}" width="{bw}" height="6" rx="3" fill="{LEVELS[0]}"/>')
        d.text(W - 48, ly + 12, "No code to show yet", 12, 400, TEXT3, anchor="end")
        return d.render()
    d.defs.append(f'<clipPath id="ac-bar"><rect x="{bx}" y="{by}" width="{bw}" height="6" rx="3"/></clipPath>')
    d.parts.append('<g clip-path="url(#ac-bar)">')
    x = bx
    for i, (name, s) in enumerate(top):
        seg = bw * s / size
        d.parts.append(f'<rect x="{x:.2f}" y="{by}" width="{max(seg - 1.5, 0.5):.2f}" height="6" fill="{LANG_SHADES[i]}"/>')
        x += seg
    d.parts.append("</g>")
    x = bx
    for i, (name, s) in enumerate(top):
        pct = s / size * 100
        txt = f"{name}  {pct:.0f}%" if pct >= 1 else f"{name}  <1%"
        if x + text_width(txt, 11.5) + 14 > W - 48:
            break
        d.parts.append(f'<rect x="{x:.1f}" y="{by + 20}" width="7" height="7" rx="1.5" fill="{LANG_SHADES[i]}"/>')
        d.text(x + 13, by + 27, txt, 11.5, 400, TEXT2)
        x += text_width(txt, 11.5) + 13 + 22
    return d.render()


# ==========================================================================

def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("what", choices=["static", "activity", "all"])
    ap.add_argument("--login", default=os.environ.get("GITHUB_REPOSITORY_OWNER", "EliKiz"))
    ap.add_argument("--sample", help="JSON file with activity data instead of the API")
    args = ap.parse_args()

    if args.what in ("static", "all"):
        save("header.svg", header())
        save("stack.svg", stack())
        save("experience.svg", experience())
        for key, *_ in PROJECTS:
            save(f"project-{key}.svg", project(key))
        for key in CONTACTS:
            save(f"contact-{key}.svg", contact(key))

    if args.what in ("activity", "all"):
        if args.sample:
            with open(args.sample, encoding="utf-8") as fh:
                data = json.load(fh)
        else:
            token = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
            if not token:
                sys.exit("Set GH_TOKEN to a GitHub token to fetch activity.")
            data = fetch_activity(args.login, token)
        save("activity.svg", activity(data))


if __name__ == "__main__":
    main()

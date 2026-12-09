"""Build the images used by the profile README.

    python tools/build.py

Everything is written to assets/. Edit the CONTENT block below to change text.
"""

from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from glass import (GLYPH, HAIRLINE, TEXT, TEXT2, TEXT3,  # noqa: E402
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

def main() -> None:
    save("header.svg", header())
    save("stack.svg", stack())
    save("experience.svg", experience())
    for key, *_ in PROJECTS:
        save(f"project-{key}.svg", project(key))
    for key in CONTACTS:
        save(f"contact-{key}.svg", contact(key))


if __name__ == "__main__":
    main()

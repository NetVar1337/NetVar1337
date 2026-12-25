#!/usr/bin/env python3
"""Render the tech stack panel (assets/stack.svg, assets/stack-mobile.svg).

Edit STACK and rerun. Logos live in scripts/icons (Simple Icons, CC0) and are
inlined, so the README never depends on a third-party image host. Entries
without a logo file are drawn as a text monogram.

Usage:
    python3 scripts/generate_stack.py
"""

from __future__ import annotations

import re
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ICONS = ROOT / "scripts" / "icons"
ASSETS = ROOT / "assets"

# palette sampled from assets/fjord.png
BG, TILE, STROKE = "#07131A", "#0D2027", "#1E3B40"
FG, MUTED, AMBER = "#F3EAD7", "#9DB3AC", "#E5AE68"
MONO = "ui-monospace, SFMono-Regular, Menlo, Consolas, monospace"

# (label, icon file or monogram, colour)
STACK = [
    ("Languages", [
        ("C++", "cplusplus", "#5C9FD6"), ("C", "c", "#A8B9CC"),
        ("Rust", "rust", "#E8A27C"), ("Python", "python", "#FFD45E"),
        ("TypeScript", "typescript", "#4E94E0"), ("JavaScript", "javascript", "#F7DF1E"),
        ("Go", "go", "#29BEE6"), ("Solidity", "solidity", "#B9BDD6"),
    ]),
    ("Reverse engineering", [
        ("IDA Pro", "IDA", FG), ("Ghidra", "GH", "#F0655A"),
        ("Binary Ninja", "BN", "#6FC3DF"), ("x64dbg", "dbg", "#E8796B"),
        ("Unicorn", "UC", "#C49BEA"), ("Zydis", "Zy", "#FF9A6B"),
        ("AFL++", "AFL", "#8FD694"), ("Windows", "windows", "#3FA9F5"),
        ("Assembly", "x64", AMBER), ("CMake", "cmake", "#6FA8DC"),
    ]),
    ("Agents & infrastructure", [
        ("MCP", "modelcontextprotocol", FG), ("LangGraph", "langchain", "#7FC8B4"),
        ("Docker", "docker", "#3FA3F5"), ("WireGuard", "wireguard", "#D9605E"),
        ("Linux", "linux", "#FCC624"), ("Node.js", "nodedotjs", "#7CC46B"),
        ("SQLite", "sqlite", "#6CB6E0"), ("Actions", "githubactions", "#5AA2FF"),
    ]),
]


def glyph(icon: str, colour: str, cx: float, cy: float, size: float) -> str:
    path = ICONS / f"{icon}.svg"
    if path.exists():
        d = re.search(r'<path d="([^"]+)"', path.read_text(encoding="utf-8")).group(1)
        return (f'<path fill="{colour}" transform="translate({cx - size / 2:g} {cy - size / 2:g}) '
                f'scale({size / 24:g})" d="{d}"/>')
    return (f'<text x="{cx:g}" y="{cy + size * .2:g}" text-anchor="middle" font-family="{MONO}" '
            f'font-size="{size * .58:g}" font-weight="700" fill="{colour}">{escape(icon)}</text>')


def render(width: int, cols: int, tile_h: int, icon: int, font: int, head: int) -> str:
    pad, gap = 40, 16
    body, y, n = [], pad, 0
    for title, items in STACK:
        body.append(f'<path d="M{pad} {y + head * .5:g}h36" stroke="{AMBER}" stroke-width="3"/>'
                    f'<text x="{pad + 50}" y="{y + head * .85:g}" font-family="{MONO}" font-size="{head}" '
                    f'font-weight="600" fill="{FG}">{escape(title)}</text>')
        y += head + 22
        # balance the rows so no section ends in a stray tile or two
        rows = -(-len(items) // cols)
        sizes = [(len(items) + r) // rows for r in range(rows)]
        cells = [(r, c, size) for r, size in enumerate(sizes) for c in range(size)]
        for (label, mark, colour), (row, col, size) in zip(items, cells):
            tile_w = (width - 2 * pad - (size - 1) * gap) / size
            x, ty = pad + col * (tile_w + gap), y + row * (tile_h + gap)
            cx = x + tile_w / 2
            body.append(
                f'<rect x="{x:g}" y="{ty}" width="{tile_w:g}" height="{tile_h}" rx="12" fill="{TILE}" stroke="{STROKE}" stroke-width="2"/>'
                f'<rect class="lamp" style="animation-delay:{col * .45 + .15 * (n // cols):g}s" x="{x:g}" y="{ty}" '
                f'width="{tile_w:g}" height="{tile_h}" rx="12" fill="{AMBER}" fill-opacity=".07" stroke="{AMBER}" stroke-width="2"/>'
                + glyph(mark, colour, cx, ty + tile_h * .4, icon)
                + f'<text x="{cx:g}" y="{ty + tile_h - 20}" text-anchor="middle" font-family="{MONO}" '
                  f'font-size="{font}" fill="{MUTED}">{escape(label)}</text>')
            n += 1
        y += rows * tile_h + (rows - 1) * gap + 40
    height = y
    desc = "; ".join(f"{t}: {', '.join(i[0] for i in items)}" for t, items in STACK)
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}" '
        f'role="img" aria-label="{escape(desc)}">\n<style>.lamp{{opacity:0;animation:sweep 9s ease-in-out infinite}}'
        '@keyframes sweep{0%,14%,100%{opacity:0}7%{opacity:1}}'
        '@media (prefers-reduced-motion:reduce){.lamp{animation:none}}</style>\n'
        f'<rect x="1" y="1" width="{width - 2}" height="{height - 2}" rx="16" fill="{BG}" stroke="{STROKE}" stroke-width="2"/>\n'
        + "\n".join(body) + "\n</svg>\n")


if __name__ == "__main__":
    (ASSETS / "stack.svg").write_text(render(1440, 8, 150, 60, 21, 24), encoding="utf-8", newline="\n")
    (ASSETS / "stack-mobile.svg").write_text(render(760, 4, 150, 60, 25, 30), encoding="utf-8", newline="\n")

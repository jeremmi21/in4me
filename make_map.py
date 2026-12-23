"""Draw the knowledge graph as a radial map: person -> systems -> factors -> meanings.

Node-link turns 179 factors into a hairball, so the hierarchy is drawn as rings: one band
per system, one wedge per factor, a dot per authored meaning with a radial label.
"""
from __future__ import annotations

import json
import math
import sqlite3
import sys
from pathlib import Path

ROOT = Path(__file__).parent
DB = ROOT / "kb.sqlite"

SIZE = 1000
CX = CY = SIZE / 2
R0, R1, R2, R3 = 134, 144, 222, 296

LIGHT = "--light" in sys.argv
PAPER = "#ffffff" if LIGHT else "#0d0e12"
INK = "#1b1a17" if LIGHT else "#e8e4da"
DIM = "#6f6b63" if LIGHT else "#8b8778"
LINE = "#e6e6e3" if LIGHT else "#262830"
GOLD = "#92703c" if LIGHT else "#d4a24c"
COLOR = ({"astro": "#b08a2e", "hd": "#6e8fb8", "asteroid": "#9b6ba6", "bazi": "#8f9754",
          "matrix": "#5f8f70", "numerology": "#b0763f"} if LIGHT else
         {"astro": "#c9a227", "hd": "#7f9cc0", "asteroid": "#b07fb8", "bazi": "#a8b06a",
          "matrix": "#7fae8f", "numerology": "#c98a4b"})
TITLE = {"astro": "Astrology", "hd": "Human Design", "asteroid": "Asteroids",
         "bazi": "BaZi", "matrix": "Destiny Matrix", "numerology": "Numerology"}


def xy(deg: float, r: float) -> tuple[float, float]:
    a = math.radians(deg)
    return CX + r * math.cos(a), CY - r * math.sin(a)


def arc(a0: float, a1: float, r_in: float, r_out: float, fill: str, opacity: float = 1.0) -> str:
    xa, ya = xy(a0, r_out)
    xb, yb = xy(a1, r_out)
    xc, yc = xy(a1, r_in)
    xd, yd = xy(a0, r_in)
    large = 1 if (a1 - a0) % 360 > 180 else 0
    return (f'<path d="M {xa:.2f} {ya:.2f} A {r_out} {r_out} 0 {large} 0 {xb:.2f} {yb:.2f} '
            f'L {xc:.2f} {yc:.2f} A {r_in} {r_in} 0 {large} 1 {xd:.2f} {yd:.2f} Z" '
            f'fill="{fill}" opacity="{opacity}" stroke="none"/>')


def main() -> int:
    if not DB.exists():
        print("no kb.sqlite — run: python build_kb.py")
        return 1
    conn = sqlite3.connect(DB)
    name = json.loads(conn.execute("SELECT doc FROM birth").fetchone()[0])["name"]
    rows = conn.execute("SELECT system, key, value FROM factor ORDER BY system, key").fetchall()
    meanings = {r[0]: r[1] for r in conn.execute("SELECT factor_key, text FROM meaning")}

    systems: dict[str, list] = {}
    for system, key, value in rows:
        systems.setdefault(system, []).append((key, value))

    rows_lookup = {key: value for _, key, value in rows}
    total = len(rows)
    per_factor = 360 / total
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {SIZE} {SIZE}" '
           f'width="{SIZE}" height="{SIZE}" font-family="Arial, Helvetica, sans-serif">',
           f'<rect width="{SIZE}" height="{SIZE}" fill="{PAPER}"/>']

    angle = 90.0
    for system, items in systems.items():
        color = COLOR[system]
        span = len(items) * per_factor
        out.append(arc(angle, angle + span - 0.6, R1, R2, color))
        for i, (key, value) in enumerate(items):
            a0 = angle + i * per_factor
            out.append(arc(a0, a0 + per_factor - 0.5, R2 + 4, R3,
                           color, 0.85 if i % 2 == 0 else 0.55))
            if key in meanings:
                mid = a0 + per_factor / 2
                dx, dy = xy(mid, R3 + 9)
                out.append(f'<circle cx="{dx:.1f}" cy="{dy:.1f}" r="3.4" fill="{GOLD}"/>')
        angle += span

    out.append(f'<circle cx="{CX}" cy="{CY}" r="{R0}" fill="{"#faf9f6" if LIGHT else "#11131a"}" stroke="{LINE}"/>')
    out.append(f'<text x="{CX}" y="{CY - 30}" fill="{GOLD}" font-size="11" '
               f'text-anchor="middle" letter-spacing="4">IN4ME</text>')
    out.append(f'<text x="{CX}" y="{CY - 2}" fill="{INK}" font-size="17" '
               f'text-anchor="middle" font-weight="600">{name}</text>')
    out.append(f'<text x="{CX}" y="{CY + 22}" fill="{DIM}" font-size="11" '
               f'text-anchor="middle">{total} factors · {len(meanings)} meanings</text>')

    named = sorted(k for k in rows_lookup if k in meanings)
    short_keys = "  ·  ".join(named[:6])
    meaning_line = f"{len(named)} meanings  ·  {short_keys}  ·  …"
    out.append(f'<text x="{CX}" y="{SIZE - 26}" fill="{DIM}" font-size="10.5" '
               f'text-anchor="middle">{meaning_line}</text>')

    legend_y = SIZE - 74
    for i, system in enumerate(("astro", "hd", "asteroid", "bazi", "matrix", "numerology")):
        items = systems.get(system, [])
        lx = 96 + (i % 3) * 300
        ly = legend_y + (i // 3) * 22
        out.append(f'<rect x="{lx}" y="{ly}" width="10" height="10" rx="2" '
                   f'fill="{COLOR[system]}"/>')
        out.append(f'<text x="{lx + 16}" y="{ly + 9}" fill="{DIM}" font-size="11">'
                   f'{TITLE[system]} {len(items)}</text>')

    if LIGHT:
        import re

        def bump(match):
            return f'{match.group(1)}="{float(match.group(2)) * 1.35:.2f}"'

        out = [re.sub(r'(font-size)="([0-9.]+)"', bump, line) for line in out]

    out.append("</svg>")
    target = ROOT / "out" / ("map-light.svg" if LIGHT else "map.svg")
    target.write_text("\n".join(out), encoding="utf-8")
    print(f"-> {target.relative_to(ROOT)} ({total} factors, {len(meanings)} meanings)")
    return 0


if __name__ == "__main__":
    sys.exit(main())

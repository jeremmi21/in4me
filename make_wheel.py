"""Draw a natal wheel from kb.sqlite as a self-contained SVG.

Geometry: the Ascendant sits at 9 o'clock; longitude increases counterclockwise on screen,
so house 1 falls below the Ascendant as printed charts show. No fonts beyond Arial: sign
names are three letters, planet names abbreviated, which renders identically everywhere.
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
R_OUTER = 448
R_SIGN = 402
R_TICK = 402
R_HOUSE_EDGE = 384
R_PLANET = 336
R_LABEL = 308
R_CENTER = 282

LIGHT = "--light" in sys.argv
INK = "#1b1a17" if LIGHT else "#e8e4da"
DIM = "#6f6b63" if LIGHT else "#8b8778"
LINE = "#e6e6e3" if LIGHT else "#262830"
PAPER = "#ffffff" if LIGHT else "#0d0e12"
GOLD = "#92703c" if LIGHT else "#d4a24c"

ASPECT_COLOR = {"opposition": "#c25a5a", "square": "#c98a4b", "trine": "#5a8fc2",
                "sextile": "#5fae8a", "quincunx": "#7a6fa8", "semisextile": "#646b78",
                "semisquare": "#8a6b4a", "sesquiquadrate": "#8a6b4a"}
SIGNS = ["ARI", "TAU", "GEM", "CAN", "LEO", "VIR",
         "LIB", "SCO", "SAG", "CAP", "AQU", "PIS"]
ABBR = {"sun": "Sun", "moon": "Moon", "mercury": "Mer", "venus": "Ven", "mars": "Mar",
        "jupiter": "Jup", "saturn": "Sat", "uranus": "Ura", "neptune": "Nep",
        "pluto": "Plu", "chiron": "Chi", "true_north_lunar_node": "N.Node",
        "true_south_lunar_node": "S.Node", "mean_lilith": "Lilith", "white_moon": "Selena"}


def to_xy(lon: float, asc: float, radius: float) -> tuple[float, float]:
    a = math.radians(180 + (lon - asc))
    return CX + radius * math.cos(a), CY - radius * math.sin(a)


def band(lon_a: float, lon_b: float, asc: float, r_in: float, r_out: float) -> str:
    xa, ya = to_xy(lon_a, asc, r_out)
    xb, yb = to_xy(lon_b, asc, r_out)
    xc, yc = to_xy(lon_b, asc, r_in)
    xd, yd = to_xy(lon_a, asc, r_in)
    large = 1 if (lon_b - lon_a) % 360 > 180 else 0
    return (f"M {xa:.2f} {ya:.2f} A {r_out} {r_out} 0 {large} 0 {xb:.2f} {yb:.2f} "
            f"L {xc:.2f} {yc:.2f} A {r_in} {r_in} 0 {large} 1 {xd:.2f} {yd:.2f} Z")


def dms(value: float) -> str:
    deg = int(value)
    minute = int(round((value - deg) * 60)) % 60
    return f"{deg}°{minute:02d}'"


def main() -> int:
    if not DB.exists():
        print("no kb.sqlite — run: python build_kb.py")
        return 1
    conn = sqlite3.connect(DB)
    rows = dict(conn.execute("SELECT key, value FROM factor"))
    birth = json.loads(conn.execute("SELECT doc FROM birth").fetchone()[0])

    def val(key, default=None):
        return json.loads(rows[key]) if key in rows else default

    asc = val("astro.ascendant.abs_pos", 0.0)
    planets = []
    for key, raw in rows.items():
        if key.startswith("astro.") and key.endswith(".abs_pos"):
            point = key.split(".")[1]
            if point in ABBR:
                planets.append({"key": point, "label": ABBR[point], "lon": json.loads(raw)})

    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {SIZE} {SIZE}" '
           f'width="{SIZE}" height="{SIZE}" font-family="Arial, Helvetica, sans-serif">',
           f'<rect width="{SIZE}" height="{SIZE}" fill="{PAPER}"/>']

    for i, sign in enumerate(SIGNS):
        fill = ("#faf9f6" if i % 2 == 0 else "#f4f3ef") if LIGHT else ("#14161c" if i % 2 == 0 else "#101218")
        out.append(f'<path d="{band(i * 30, i * 30 + 30, asc, R_SIGN, R_OUTER)}" '
                   f'fill="{fill}" stroke="{LINE}" stroke-width="0.8"/>')
        mx, my = to_xy(i * 30 + 15, asc, (R_SIGN + R_OUTER) / 2)
        out.append(f'<text x="{mx:.1f}" y="{my + 5:.1f}" fill="{GOLD}" font-size="13" '
                   f'text-anchor="middle" letter-spacing="1.5">{sign}</text>')

    for d in range(360):
        if d % 10 == 0:
            r1, w, op = R_TICK - 14, 1.1, 0.55
        elif d % 5 == 0:
            r1, w, op = R_TICK - 8, 0.8, 0.4
        else:
            r1, w, op = R_TICK - 4, 0.5, 0.25
        x1, y1 = to_xy(d, asc, R_TICK)
        x2, y2 = to_xy(d, asc, r1)
        out.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
                   f'stroke="{DIM}" stroke-width="{w}" opacity="{op}"/>')

    for i in range(1, 13):
        cusp = val(f"astro.house.{i}.cusp")
        if not cusp:
            continue
        x1, y1 = to_xy(cusp["abs_pos"], asc, R_HOUSE_EDGE)
        x2, y2 = to_xy(cusp["abs_pos"], asc, R_CENTER)
        major = i in (1, 4, 7, 10)
        out.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
                   f'stroke="{INK if major else LINE}" stroke-width="{1.5 if major else 0.9}" '
                   f'opacity="{0.75 if major else 0.6}"/>')
        lx, ly = to_xy(cusp["abs_pos"] + 15, asc, R_CENTER + 14)
        out.append(f'<text x="{lx:.1f}" y="{ly:.1f}" fill="{DIM}" font-size="11" '
                   f'text-anchor="middle">{i}</text>')

    out.append(f'<circle cx="{CX}" cy="{CY}" r="{R_CENTER}" fill="{PAPER}" '
               f'stroke="{LINE}" stroke-width="0.8"/>')
    by_key = {p["key"]: p for p in planets}
    for key, raw in rows.items():
        if not key.startswith("astro.aspect."):
            continue
        a_name, b_name, kind = key.replace("astro.aspect.", "").split("|")
        a, b = by_key.get(a_name.lower()), by_key.get(b_name.lower())
        if not a or not b:
            continue
        orb = json.loads(raw)["orb"]
        x1, y1 = to_xy(a["lon"], asc, R_PLANET)
        x2, y2 = to_xy(b["lon"], asc, R_PLANET)
        out.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
                   f'stroke="{ASPECT_COLOR.get(kind, DIM)}" stroke-width="1.1" '
                   f'opacity="{max(0.25, 0.85 - orb * 0.06):.2f}"/>')

    out.append(f'<circle cx="{CX}" cy="{CY}" r="{R_CENTER}" fill="{PAPER}" '
               f'stroke="{LINE}" stroke-width="0.8"/>')

    # spread crowded labels along the same radius; the tick keeps the true position
    planets.sort(key=lambda p: p["lon"])
    MIN_GAP = 7.2 * (1.45 if LIGHT else 1.0)
    for i, planet in enumerate(planets):
        planet["label_lon"] = planet["lon"]
        if i:
            floor = planets[i - 1]["label_lon"] + MIN_GAP
            if planet["label_lon"] < floor:
                planet["label_lon"] = floor

    for planet in planets:
        x, y = to_xy(planet["label_lon"], asc, R_PLANET)
        tx, ty = to_xy(planet["lon"], asc, R_TICK)
        if abs(planet["label_lon"] - planet["lon"]) > 0.3:
            out.append(f'<line x1="{x:.1f}" y1="{y:.1f}" x2="{tx:.1f}" y2="{ty:.1f}" '
                       f'stroke="{GOLD}" stroke-width="0.5" opacity="0.3"/>')
        out.append(f'<circle cx="{tx:.1f}" cy="{ty:.1f}" r="2.2" fill="{GOLD}"/>')
        out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="19" fill="{PAPER}" '
                   f'stroke="{LINE}" stroke-width="0.8"/>')
        out.append(f'<text x="{x:.1f}" y="{y - 2:.1f}" fill="{INK}" font-size="9.5" '
                   f'text-anchor="middle" font-weight="700">{planet["label"]}</text>')
        out.append(f'<text x="{x:.1f}" y="{y + 9:.1f}" fill="{DIM}" font-size="8" '
                   f'text-anchor="middle">{dms(planet["lon"] % 30)}</text>')

    for lon, label in ((asc, "ASC"), (val("astro.medium_coeli.abs_pos"), "MC")):
        if lon is None:
            continue
        x1, y1 = to_xy(lon, asc, R_TICK)
        x2, y2 = to_xy(lon, asc, R_CENTER)
        out.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
                   f'stroke="{GOLD}" stroke-width="1.8"/>')
        lx, ly = to_xy(lon, asc, R_OUTER + 16)
        out.append(f'<text x="{lx:.1f}" y="{ly:.1f}" fill="{GOLD}" font-size="12" '
                   f'text-anchor="middle" font-weight="700" letter-spacing="1">{label}</text>')

    out.append(f'<text x="{CX}" y="{CY - 46}" fill="{GOLD}" font-size="13" '
               f'text-anchor="middle" letter-spacing="4">IN4ME</text>')
    out.append(f'<text x="{CX}" y="{CY - 16}" fill="{INK}" font-size="21" '
               f'text-anchor="middle">{birth["name"]}</text>')
    out.append(f'<text x="{CX}" y="{CY + 8}" fill="{DIM}" font-size="12" text-anchor="middle">'
               f'{birth["date"]} · {birth["time"]} · {birth["city"]}, {birth["nation"]}</text>')
    sun, moon = by_key.get("sun"), by_key.get("moon")
    if sun and moon:
        out.append(f'<text x="{CX}" y="{CY + 34}" fill="{DIM}" font-size="12" '
                   f'text-anchor="middle">Sun {SIGNS[int(sun["lon"] // 30)]} · '
                   f'Moon {SIGNS[int(moon["lon"] // 30)]} · ASC {SIGNS[int(asc // 30)]}</text>')
    legend = ["opposition", "square", "trine", "sextile"]
    step = 96 if LIGHT else 80
    lx0 = CX - step * 1.5
    for i, kind in enumerate(legend):
        x = lx0 + i * step
        out.append(f'<line x1="{x}" y1="{CY + 62}" x2="{x + 18}" y2="{CY + 62}" '
                   f'stroke="{ASPECT_COLOR[kind]}" stroke-width="2"/>')
        out.append(f'<text x="{x + 24}" y="{CY + 66}" fill="{DIM}" font-size="10">{kind}</text>')

    if LIGHT:
        # the page shows the wheel at ~57% of its natural size; scale type and strokes to match
        import re

        def bump(match):
            return f'{match.group(1)}="{float(match.group(2)) * 1.45:.2f}"'

        out = [re.sub(r'(font-size|stroke-width)="([0-9.]+)"', bump, line) for line in out]

    out.append("</svg>")
    target = ROOT / "out" / ("wheel-light.svg" if LIGHT else "wheel.svg")
    target.parent.mkdir(exist_ok=True)
    target.write_text("\n".join(out), encoding="utf-8")
    aspects = len([k for k in rows if k.startswith("astro.aspect.")])
    print(f"-> {target.relative_to(ROOT)} ({target.stat().st_size // 1024} KB, "
          f"{len(planets)} planets, {aspects} aspects)")
    return 0


if __name__ == "__main__":
    sys.exit(main())

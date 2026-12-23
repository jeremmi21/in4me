"""Transit calendar: when each contact starts, goes exact, and ends.

Positions come from libephemeris directly (one call per planet per day), the natal
chart comes from kb.sqlite, and the aspect list matches compute/transits.py so the
dates explain exactly what the Today screen shows.
"""
from __future__ import annotations

import json
import math
import sqlite3
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

import libephemeris as L

ROOT = Path(__file__).parent.parent
DB = ROOT / "kb.sqlite"

ASPECTS = [(0, "conjunction"), (60, "sextile"), (90, "square"), (120, "trine"),
           (180, "opposition")]
PLANETS = [("mars", L.MARS), ("jupiter", L.JUPITER), ("saturn", L.SATURN),
           ("uranus", L.URANUS), ("neptune", L.NEPTUNE), ("pluto", L.PLUTO)]
ORB = {"mars": 2.5, "jupiter": 3.0, "saturn": 3.0, "uranus": 2.0, "neptune": 2.0,
       "pluto": 2.0}
DEG = 1.0


def natal_points() -> dict[str, float]:
    conn = sqlite3.connect(DB)
    rows = dict(conn.execute("SELECT key, value FROM factor"))
    out = {}
    for key, raw in rows.items():
        if not key.endswith(".abs_pos"):
            continue
        point = key.split(".")[1]
        if point in ("ascendant", "descendant", "medium_coeli", "imum_coeli",
                     "true_south_lunar_node"):  # the south node is the axis, reported once
            continue
        out[point] = json.loads(raw)
    return out


def separation(a: float, b: float) -> float:
    return abs((a - b + 180) % 360 - 180)


def positions(start: date, days: int) -> dict[str, list[tuple[date, float]]]:
    out = {name: [] for name, _ in PLANETS}
    for i in range(days):
        day = start + timedelta(days=i)
        jd = L.julday(day.year, day.month, day.day, 0.0)
        for name, body in PLANETS:
            out[name].append((day, L.calc_ut(jd, body)[0][0]))
    return out


def events(start: date, days: int = 366) -> list[dict]:
    natal = natal_points()
    series = positions(start, days)
    found = []

    for name, samples in series.items():
        limit = ORB[name]
        for point, natal_lon in natal.items():
            for aspect, kind in ASPECTS:
                runs: list[list[tuple[int, float]]] = []
                run: list[tuple[int, float]] = []
                for i, (day, lon) in enumerate(samples):
                    gap = abs(separation(lon, natal_lon) - aspect)
                    if gap <= limit:
                        run.append((i, gap))
                    elif run:
                        runs.append(run)
                        run = []
                if run:
                    runs.append(run)

                for run in runs:
                    best_index, best_gap = min(run, key=lambda t: t[1])
                    touches_edge = best_index in (0, len(samples) - 1)
                    found.append({
                        "transit": name,
                        "aspect": kind,
                        "natal": point,
                        "start": samples[run[0][0]][0].isoformat(),
                        "end": samples[run[-1][0]][0].isoformat(),
                        "exact": samples[best_index][0].isoformat(),
                        "exact_orb": round(best_gap, 3),
                        "orb_limit": limit,
                        "ongoing": touches_edge,
                    })

    found.sort(key=lambda e: (e["exact"], e["transit"]))
    return found


def current(start: date | None = None) -> dict:
    today = start or datetime.now(timezone.utc).date()
    return {"from": today.isoformat(), "events": events(today)}


if __name__ == "__main__":
    today = datetime.now(timezone.utc).date()
    out = events(today)
    print(f"{len(out)} contacts in the next 366 days")
    for e in out[:12]:
        print(f"  {e['exact']}  {e['transit']:8} {e['aspect']:11} {e['natal']:22} "
              f"orb {e['exact_orb']:.2f} ({e['start']} → {e['end']})")

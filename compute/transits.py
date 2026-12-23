"""Transits: the sky now against the natal chart. The moment is passed in, never read here."""
from __future__ import annotations

import json
import sqlite3
from datetime import datetime
from pathlib import Path

from kerykeion import AstrologicalSubjectFactory

ROOT = Path(__file__).parent.parent
DB = ROOT / "kb.sqlite"

ASPECTS = [(0, "conjunction"), (60, "sextile"), (90, "square"), (120, "trine"),
           (180, "opposition")]
FAST = {"moon", "mercury", "venus", "sun", "mars"}
ORB = {"moon": 2.0, "sun": 2.0, "mercury": 2.0, "venus": 2.0, "mars": 1.5}


def _orb(planet: str) -> float:
    return ORB.get(planet, 1.0)


def _angle(a: float, b: float) -> float:
    return abs((a - b + 180) % 360 - 180)


def chart_at(birth: dict, when: datetime):
    return AstrologicalSubjectFactory.from_iso_utc_time(
        "Transit", when.isoformat(), birth["city"], birth.get("nation", ""),
        lng=birth["lng"], lat=birth["lat"], online=False)


def natal_points() -> dict[str, dict]:
    if not DB.exists():
        raise SystemExit("no kb.sqlite — run: python build_kb.py")
    conn = sqlite3.connect(DB)
    rows = dict(conn.execute("SELECT key, value FROM factor"))
    out = {}
    for key, raw in rows.items():
        if not key.endswith(".abs_pos"):
            continue
        point = key.split(".")[1]
        if point in ("ascendant", "descendant", "medium_coeli", "imum_coeli"):
            continue
        out[point] = {"lon": json.loads(raw),
                      "sign": json.loads(rows.get(f"astro.{point}.sign", '""')),
                      "position": json.loads(rows.get(f"astro.{point}.position", "null"))}
    return out


def hits(birth: dict, when: datetime) -> list[dict]:
    sky = chart_at(birth, when)
    natal = natal_points()
    found = []
    for transit in ("sun", "moon", "mercury", "venus", "mars", "jupiter", "saturn",
                    "uranus", "neptune", "pluto"):
        body = getattr(sky, transit, None)
        if body is None:
            continue
        lon = body.model_dump()["abs_pos"]
        orb_limit = _orb(transit)
        for point, data in natal.items():
            separation = _angle(lon, data["lon"])
            for angle, kind in ASPECTS:
                orb = abs(separation - angle)
                if orb <= orb_limit:
                    found.append({
                        "transit": transit, "aspect": kind, "natal": point, "orb": round(orb, 2),
                        "retrograde": bool(body.model_dump().get("retrograde")),
                        "natal_sign": data["sign"],
                        "natal_position": data["position"],
                        "weight": round(1 - orb / orb_limit, 2),
                    })
    found.sort(key=lambda h: (h["transit"] not in FAST, -h["weight"]))
    return found


def meanings(keys: list[str]) -> dict[str, str]:
    conn = sqlite3.connect(DB)
    out = {}
    for key in keys:
        row = conn.execute(
            "SELECT text FROM meaning WHERE factor_key = ? ORDER BY status = 'approved' DESC LIMIT 1",
            (key,)).fetchone()
        if row:
            out[key] = row[0]
    return out

"""Asteroid factors from the cached Horizons vectors. No network here."""
from __future__ import annotations

import json
from pathlib import Path

from .astro import HOUSE_ATTRS, build_subject

CACHE = Path(__file__).parent.parent / "corpus" / "asteroids.json"
SIGNS = ["Ari", "Tau", "Gem", "Can", "Leo", "Vir", "Lib", "Sco", "Sag", "Cap", "Aqu", "Pis"]


HOUSE_NAMES = ["First_House", "Second_House", "Third_House", "Fourth_House", "Fifth_House",
               "Sixth_House", "Seventh_House", "Eighth_House", "Ninth_House", "Tenth_House",
               "Eleventh_House", "Twelfth_House"]


def _house(longitude: float, cusps: list[float]) -> str:
    for i, start in enumerate(cusps):
        end = cusps[(i + 1) % 12]
        span = (end - start) % 360
        if (longitude - start) % 360 <= span:
            return HOUSE_NAMES[i]
    return "unknown"


def factors(birth) -> list[dict]:
    if not CACHE.exists():
        return []
    data = json.loads(CACHE.read_text(encoding="utf-8"))
    subject = build_subject(birth)
    cusps = [getattr(subject, attr).abs_pos for attr in HOUSE_ATTRS]
    known = birth.get("time_precision") in ("exact", "minute")
    rows = []
    for name, body in data.items():
        if name.startswith("_"):
            continue
        lon = body["lon"]
        value = {"sign": SIGNS[int(lon // 30)], "position": round(lon % 30, 4),
                 "abs_pos": lon, "lat": body["lat"], "meaning_hint": body["meaning"]}
        rows.append({"system": "asteroid", "key": f"asteroid.{name}",
                     "value": value, "source": "JPL Horizons",
                     "confidence": "high" if known else "low"})
        if known:
            rows.append({"system": "asteroid", "key": f"asteroid.{name}.house",
                         "value": _house(lon, cusps), "source": "JPL Horizons",
                         "confidence": "high"})
    return rows

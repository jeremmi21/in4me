"""BaZi (Four Pillars) factors from the vendored MIT engine.

Vendored at vendor/bazi_engine — zero dependencies, solar terms computed from the Sun's
apparent longitude rather than hardcoded Li Chun dates. The engine's own tests are kept.
"""
from __future__ import annotations

import sys
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

VENDOR = Path(__file__).parent.parent / "vendor"
if str(VENDOR) not in sys.path:
    sys.path.insert(0, str(VENDOR))

from bazi_engine import build_chart  # noqa: E402


GODS = {"比肩": "Friend", "劫财": "Rob Wealth", "正印": "Direct Resource",
        "偏印": "Indirect Resource", "食神": "Eating God", "伤官": "Hurting Officer",
        "正财": "Direct Wealth", "偏财": "Indirect Wealth", "正官": "Direct Officer",
        "七杀": "Seven Killings"}


def _row(key, value, conf, source="bazi-engine"):
    return {"system": "bazi", "key": key, "value": value, "source": source, "confidence": conf}


def factors(birth) -> list[dict]:
    year, month, day = (int(x) for x in birth["date"].split("-"))
    hour, minute = (int(x) for x in birth["time"].split(":"))
    zone = ZoneInfo(birth["tz"])
    local = datetime(year, month, day, hour, minute, tzinfo=zone)
    offset = local.utcoffset().total_seconds() / 3600
    chart = build_chart(local.replace(tzinfo=None), offset,
                        gender=birth.get("gender", "unknown"))

    exact = birth.get("time_precision") in ("exact", "minute")
    conf = "high" if exact else "low"
    rows = []

    for name, pillar in chart["pillars"].items():
        if name == "hour" and not exact:
            continue
        rows.append(_row(f"bazi.pillar.{name}", {
            "stem": pillar["stem"]["pinyin"], "branch": pillar["branch"]["pinyin"],
            "animal": pillar["branch"]["animal"], "na_yin": pillar["na_yin"],
        }, conf))

    dm = chart["day_master"]
    rows += [
        _row("bazi.day_master", {"pinyin": dm["pinyin"], "element": dm["element"],
                                 "polarity": dm["polarity"]}, conf),
        _row("bazi.strength", {"label": dm["strength"], "support_ratio": dm["support_ratio"]}, conf),
    ]
    for element, tally in chart["element_balance"].items():
        rows.append(_row(f"bazi.element.{element.lower()}", tally, conf))
    rows.append(_row("bazi.dominant_element", chart["dominant_element"], conf))
    rows.append(_row("bazi.weakest_element", chart["weakest_element"], conf))
    rows.append(_row("bazi.favourable", chart["favourable"]["favourable"], conf))
    rows.append(_row("bazi.unfavourable", chart["favourable"]["unfavourable"], conf))

    for name, god in chart["ten_gods"].items():
        if name == "day_branch_hidden":
            continue
        if name == "hour" and not exact:
            continue
        rows.append(_row(f"bazi.ten_god.{name}", {"en": god["en"], "han": god["han"]}, conf))

    luck = chart["luck"]
    rows.append(_row("bazi.luck.start_age", luck["start_age_years"], conf))
    rows.append(_row("bazi.luck.direction", luck["direction"], conf))
    for pillar in luck["pillars"]:
        rows.append(_row(f"bazi.luck.{pillar['index']}", {
            "start_year": pillar["start_year"], "age_start": pillar["age_start"],
            "age_end": pillar["age_end"], "stem": pillar["stem"],
            "branch": pillar["branch"],
            "ten_god": {"han": pillar["ten_god_stem"],
                        "en": GODS.get(pillar["ten_god_stem"], "")},
        }, conf))

    rows.append(_row("bazi.zodiac", chart["zodiac"]["animal"], conf))
    return rows


if __name__ == "__main__":
    demo = {"date": "1990-01-15", "time": "12:00", "time_precision": "exact",
            "tz": "Europe/London", "gender": "female"}
    got = {r["key"]: r["value"] for r in factors(demo)}
    print(got["bazi.pillar.year"], got["bazi.pillar.day"], got["bazi.pillar.hour"])
    assert got["bazi.pillar.year"]["stem"] == "Jia"
    assert got["bazi.pillar.hour"]["branch"] == "Wu"
    print(got["bazi.day_master"], got["bazi.strength"], len(got), "factors")

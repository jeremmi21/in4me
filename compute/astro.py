"""Western astrology factors via Kerykeion. Offline: coordinates and tz come from birth.json."""
from __future__ import annotations

from kerykeion import AstrologicalSubjectFactory, AspectsFactory

POINTS = [
    "sun", "moon", "mercury", "venus", "mars", "jupiter", "saturn",
    "uranus", "neptune", "pluto", "chiron", "mean_lilith",
    "true_north_lunar_node", "true_south_lunar_node",
    "ceres", "pallas", "juno", "vesta", "white_moon",
]
ANGLES = ["ascendant", "descendant", "medium_coeli", "imum_coeli"]

HOUSE_ATTRS = [
    "first_house", "second_house", "third_house", "fourth_house", "fifth_house",
    "sixth_house", "seventh_house", "eighth_house", "ninth_house", "tenth_house",
    "eleventh_house", "twelfth_house",
]


def _row(key, value, confidence, source="kerykeion"):
    return {"system": "astro", "key": key, "value": value, "source": source,
            "confidence": confidence}


def build_subject(birth, time=None):
    # Pre-standard-time births are LMT at the birthplace: Kerykeion derives that from
    # `lng`, not from the tz rule (Europe/Berlin LMT is Berlin's meridian and would move
    # the Ascendant ~3.6 degrees). Sites that use the zone's LMT will disagree with us.
    y, m, d = (int(x) for x in birth["date"].split("-"))
    hh, mm = (int(x) for x in (time or birth["time"]).split(":"))
    return AstrologicalSubjectFactory.from_birth_data(
        birth.get("name") or "in4me",
        y, m, d, hh, mm,
        birth["city"], birth.get("nation", ""),
        lng=birth["lng"], lat=birth["lat"],
        tz_str=birth["tz"],
        online=False,
        active_points=["Sun", "Moon", "Mercury", "Venus", "Mars", "Jupiter", "Saturn",
                       "Uranus", "Neptune", "Pluto", "True_North_Lunar_Node",
                       "True_South_Lunar_Node", "Chiron", "Mean_Lilith", "White_Moon",
                       "Ceres", "Pallas", "Juno", "Vesta"],
    )


def factors(birth):
    """Return factor rows. Time-dependent keys are dropped when the time is not trusted."""
    if birth.get("time_precision") in ("unknown", "window"):
        return _signs_only(birth)
    subject = build_subject(birth)
    known_time = birth.get("time_precision") in ("exact", "minute")
    conf = "high" if known_time else "low"
    rows = []

    for attr in POINTS:
        point = getattr(subject, attr, None)
        if point is None:
            continue
        p = point.model_dump()
        base = f"astro.{attr}"
        rows.append(_row(f"{base}.sign", p["sign"], conf))
        rows.append(_row(f"{base}.position", round(p["position"], 4), conf))
        rows.append(_row(f"{base}.abs_pos", round(p["abs_pos"], 4), conf))
        if p.get("retrograde"):
            rows.append(_row(f"{base}.retrograde", True, conf))
        if known_time and p.get("house"):
            rows.append(_row(f"{base}.house", p["house"], conf))

    if known_time:
        for attr in ANGLES:
            p = getattr(subject, attr).model_dump()
            rows.append(_row(f"astro.{attr}.sign", p["sign"], conf))
            rows.append(_row(f"astro.{attr}.position", round(p["position"], 4), conf))
            rows.append(_row(f"astro.{attr}.abs_pos", round(p["abs_pos"], 4), conf))
        for i, attr in enumerate(HOUSE_ATTRS, start=1):
            p = getattr(subject, attr).model_dump()
            rows.append(_row(f"astro.house.{i}.cusp",
                             {"sign": p["sign"], "position": round(p["position"], 4),
                              "abs_pos": round(p["abs_pos"], 4)}, conf))

    aspects = AspectsFactory.single_chart_aspects(subject).model_dump()["aspects"]
    keep = {p.capitalize() for p in POINTS} | {"Ascendant", "Medium_Coeli"}
    for a in aspects:
        if a["p1_name"] not in keep or a["p2_name"] not in keep:
            continue
        rows.append(_row(
            f"astro.aspect.{a['p1_name']}|{a['p2_name']}|{a['aspect']}",
            {"orb": round(a["orbit"], 3), "movement": a["aspect_movement"]}, conf))

    rows.append(_row("astro.chart.julian_day", subject.julian_day, "high"))
    rows.append(_row("astro.chart.house_system", subject.houses_system_name, "high"))
    return rows


def _signs_only(birth):
    """No birth time: keep only signs that hold for every minute of the birth date."""
    start, end = build_subject(birth, "00:00"), build_subject(birth, "23:59")
    rows = [_row("astro.chart.time_basis", "date only: signs kept, houses and angles omitted", "low")]
    for attr in POINTS:
        a, b = getattr(start, attr, None), getattr(end, attr, None)
        if a is None or b is None:
            continue
        if a.sign == b.sign:
            rows.append(_row(f"astro.{attr}.sign", a.sign, "low"))
        else:
            rows.append(_row(f"astro.{attr}.sign_range", [a.sign, b.sign], "low"))
    return rows

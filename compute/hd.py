"""Human Design bodygraph from libephemeris longitudes.

Gate wheel, channel and centre tables from geodetheseeker/human-design-py (MIT).
Only 14 activations matter: Sun, Earth, nodes, Moon..Pluto, at birth and at the
moment the Sun stood 88 degrees behind its birth longitude (the Design date).
"""
from __future__ import annotations

from datetime import datetime
from zoneinfo import ZoneInfo

import libephemeris as L

from .astro import build_subject

GATE_SEQUENCE = [
    25, 17, 21, 51, 42, 3, 27, 24, 2, 23, 8, 20,
    16, 35, 45, 12, 15, 52, 39, 53, 62, 56, 31, 33,
    7, 4, 29, 59, 40, 64, 47, 6, 46, 18, 48, 57,
    32, 50, 28, 44, 1, 43, 14, 34, 9, 5, 26, 11,
    10, 58, 38, 54, 61, 60, 41, 19, 13, 49, 30, 55,
    37, 63, 22, 36,
]
WHEEL_START = 358.25  # gate 25 begins at 28°15' Pisces

CENTERS = {
    "Head": [61, 63, 64],
    "Ajna": [4, 11, 17, 24, 43, 47],
    "Throat": [8, 12, 16, 20, 23, 31, 33, 35, 45, 56, 62],
    "Self": [1, 2, 7, 10, 13, 15, 25, 46],
    "Sacral": [3, 5, 9, 14, 27, 29, 34, 42, 59],
    "Root": [19, 28, 38, 39, 41, 52, 53, 54, 58, 60],
    "Spleen": [18, 28, 32, 44, 48, 50, 57],
    "Solar Plexus": [6, 22, 30, 36, 37, 49, 55],
    "Heart": [21, 26, 40, 51],
}
CHANNEL_CENTERS = {
    (1, 8): ("Self", "Throat"), (2, 14): ("Self", "Sacral"), (3, 60): ("Sacral", "Root"),
    (4, 63): ("Ajna", "Head"), (5, 15): ("Sacral", "Self"), (6, 59): ("Solar Plexus", "Sacral"),
    (7, 31): ("Self", "Throat"), (9, 52): ("Sacral", "Root"), (10, 20): ("Self", "Throat"),
    (10, 34): ("Self", "Sacral"), (10, 57): ("Self", "Spleen"), (11, 56): ("Ajna", "Throat"),
    (12, 22): ("Throat", "Solar Plexus"), (13, 33): ("Self", "Throat"),
    (16, 48): ("Throat", "Spleen"), (17, 62): ("Ajna", "Throat"), (18, 58): ("Spleen", "Root"),
    (19, 49): ("Root", "Solar Plexus"), (20, 34): ("Throat", "Sacral"),
    (20, 57): ("Throat", "Spleen"), (21, 45): ("Heart", "Throat"), (23, 43): ("Throat", "Ajna"),
    (24, 61): ("Ajna", "Head"), (25, 51): ("Self", "Heart"), (26, 44): ("Heart", "Spleen"),
    (27, 50): ("Sacral", "Spleen"), (28, 38): ("Spleen", "Root"), (29, 46): ("Sacral", "Self"),
    (30, 41): ("Solar Plexus", "Root"), (32, 54): ("Spleen", "Root"),
    (34, 57): ("Sacral", "Spleen"), (35, 36): ("Throat", "Solar Plexus"),
    (37, 40): ("Solar Plexus", "Heart"), (39, 55): ("Root", "Solar Plexus"),
    (42, 53): ("Sacral", "Root"), (47, 64): ("Ajna", "Head"),
}
ACTIVATIONS = [
    ("Sun", L.SUN), ("Earth", None), ("N.Node", None), ("S.Node", None),
    ("Moon", L.MOON), ("Mercury", L.MERCURY), ("Venus", L.VENUS), ("Mars", L.MARS),
    ("Jupiter", L.JUPITER), ("Saturn", L.SATURN), ("Uranus", L.URANUS),
    ("Neptune", L.NEPTUNE), ("Pluto", L.PLUTO),
]
MOTORS = {"Sacral", "Heart", "Solar Plexus", "Root"}
AUTHORITY_ORDER = [("Solar Plexus", "Emotional"), ("Sacral", "Sacral"), ("Spleen", "Splenic"),
                   ("Heart", "Ego"), ("Self", "Self-Projected")]


def jd_for(birth, hh: int, mm: int) -> float:
    y, m, d = (int(x) for x in birth["date"].split("-"))
    offset = datetime(y, m, d, hh, mm, tzinfo=ZoneInfo(birth["tz"])).utcoffset()
    return L.julday(y, m, d, hh + mm / 60 - offset.total_seconds() / 3600)


def _sun(jd: float) -> float:
    return L.calc_ut(jd, L.SUN)[0][0]


def _true_node(jd: float) -> float:
    return L.calc_ut(jd, getattr(L, "TRUE_NODE", 11))[0][0]


def _needle(jd: float, planet: int | None) -> float:
    if planet is not None:
        return L.calc_ut(jd, planet)[0][0]
    return _true_node(jd)


def design_jd(personality_jd: float) -> float:
    """JD at which the Sun stood 88 degrees behind its longitude at birth."""
    target = (_sun(personality_jd) - 88) % 360
    lo, hi = personality_jd - 100, personality_jd - 80
    for _ in range(60):
        mid = (lo + hi) / 2
        diff = (_sun(mid) - target + 180) % 360 - 180
        if abs(diff) < 1e-7:
            return mid
        if diff > 0:
            hi = mid
        else:
            lo = mid
    return (lo + hi) / 2


def gate_line(longitude: float) -> str:
    span = 360 / 64
    adjusted = (longitude - WHEEL_START) % 360
    index = int(adjusted / span) % 64
    line = int((adjusted % span) / (span / 6)) + 1
    return f"{GATE_SEQUENCE[index]}.{line}"


def activations(jd: float) -> dict[str, str]:
    out = {}
    sun = _sun(jd)
    for name, planet in ACTIVATIONS:
        if name == "Earth":
            lon = (sun + 180) % 360
        elif name == "S.Node":
            lon = (_true_node(jd) + 180) % 360
        else:
            lon = _needle(jd, planet)
        out[name] = gate_line(lon)
    return out


def _components(graph: dict[str, set[str]]) -> int:
    seen, count = set(), 0
    for start in graph:
        if start in seen:
            continue
        count += 1
        stack = [start]
        while stack:
            node = stack.pop()
            if node in seen:
                continue
            seen.add(node)
            stack.extend(graph[node] - seen)
    return count


def factors(birth) -> list[dict]:
    if birth.get("time_window"):
        return _stable_across(birth, _window_minutes(birth["time_window"]))
    precise = birth.get("time_precision") in ("exact", "minute", "hour")
    if not precise:
        return _stable_across(birth, range(0, 24 * 60, 60))
    return rows_at(build_subject(birth).julian_day,
                   "high" if birth["time_precision"] in ("exact", "minute") else "low")


def _window_minutes(window) -> range:
    to_min = lambda t: int(t.split(":")[0]) * 60 + int(t.split(":")[1])
    return range(to_min(window[0]), to_min(window[1]) + 1, 5)


def _stable_across(birth, minutes) -> list[dict]:
    """Keep only facts identical at every sampled minute of the available window."""
    samples = [{r["key"]: r["value"] for r in rows_at(jd_for(birth, m // 60, m % 60))}
               for m in minutes]
    keys = set(samples[0])
    return [{"system": "hd", "key": key, "value": samples[0][key], "source": "libephemeris",
             "confidence": "stable_across_known_window"}
            for key in keys
            if all(sample.get(key) == samples[0][key] for sample in samples[1:])]


def rows_at(p_jd: float, conf: str = "high") -> list[dict]:
    d_jd = design_jd(p_jd)
    personality, design = activations(p_jd), activations(d_jd)

    gates = {gl.split(".")[0] for gl in list(personality.values()) + list(design.values())}
    channels = [(a, b) for a, b in CHANNEL_CENTERS if str(a) in gates and str(b) in gates]
    graph = {c: set() for c in CENTERS}
    for a, b in channels:
        c1, c2 = CHANNEL_CENTERS[(a, b)]
        graph[c1].add(c2)
        graph[c2].add(c1)
    defined = {c for c in CENTERS if graph[c]}

    if not defined:
        hd_type = "Reflector"
    elif "Sacral" in defined:
        hd_type = "Manifesting Generator" if _reaches_motor_from_throat(graph) else "Generator"
    else:
        hd_type = "Manifestor" if _reaches_motor_from_throat(graph) else "Projector"

    authority = next((name for center, name in AUTHORITY_ORDER if center in defined),
                     "Mental/Outer")
    splits = _components({c: graph[c] for c in defined})
    definition = {0: "None", 1: "Single", 2: "Split", 3: "Triple Split"}.get(splits, "Quad Split")

    rows = [
        ("hd.type", hd_type), ("hd.authority", authority), ("hd.definition", definition),
        ("hd.profile", f"{personality['Sun'].split('.')[1]}/{design['Sun'].split('.')[1]}"),
        ("hd.design_jd", round(d_jd, 5)),
        ("hd.personality_jd", round(p_jd, 5)),
    ]
    for center in CENTERS:
        rows.append((f"hd.center.{center.lower().replace(' ', '_')}",
                     "defined" if center in defined else "open"))
    for name, value in personality.items():
        rows.append((f"hd.gate.p.{name.lower().replace('.', '')}", value))
    for name, value in design.items():
        rows.append((f"hd.gate.d.{name.lower().replace('.', '')}", value))
    rows.append(("hd.channels", sorted(f"{a}-{b}" for a, b in channels)))
    return [{"system": "hd", "key": k, "value": v, "source": "libephemeris", "confidence": conf}
            for k, v in rows]


def _reaches_motor_from_throat(graph) -> bool:
    seen, stack = set(), ["Throat"]
    while stack:
        node = stack.pop()
        if node in seen:
            continue
        seen.add(node)
        if node in MOTORS:
            return True
        stack.extend(graph[node] - seen)
    return False


if __name__ == "__main__":
    demo = {"name": "Sample", "date": "1879-03-14", "time": "11:30", "time_precision": "exact",
            "city": "Ulm", "nation": "Germany", "tz": "Europe/Berlin",
            "lat": 48.4011, "lng": 9.9876}
    got = {r["key"]: r["value"] for r in factors(demo)}
    print(got["hd.type"], got["hd.profile"], got["hd.authority"], got["hd.definition"])
    print({k: v for k, v in got.items() if k.startswith("hd.gate.p")})

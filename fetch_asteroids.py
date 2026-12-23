"""One-time fetch of asteroid positions at the birth instant, cached for offline compute.

Source: JPL Horizons, geometric geocentric ecliptic vectors (J2000), one request per body.
Re-run only if the birth time changes.
"""
from __future__ import annotations

import json
import math
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

from compute.astro import build_subject

ROOT = Path(__file__).parent
CACHE = ROOT / "corpus" / "asteroids.json"

# name in the KB -> (Horizons small-body id, what the body is read for)
BODIES = {
    "echo": ("60", "repetition, being heard or not"),
    "narcissus": ("37117", "self-image, the reflection"),
    "eros": ("433", "desire, erotic drive"),
    "psyche": ("16", "the soul, what it is shaped by"),
    "amor": ("1221", "devotion, love given"),
    "sappho": ("80", "poetry, same-sex love, craft"),
    "karma": ("3811", "repetition of consequence"),
    "hygeia": ("10", "health as a practice"),
    "hekate": ("100", "crossroads, the underworld"),
    "orpheus": ("3361", "music, descent and return"),
    "urania": ("30", "astronomy, the starry order"),
    "lucifer": ("1930", "the light-bringer, pride"),
}


def horizons_vectors(body: str, jd: float) -> tuple[float, float, float]:
    url = "https://ssd.jpl.nasa.gov/api/horizons.api?" + urllib.parse.urlencode({
        "format": "text", "COMMAND": f"'{body};'", "EPHEM_TYPE": "VECTORS",
        "CENTER": "'500@399'", "TLIST": f"'{jd}'", "REF_PLANE": "ECLIPTIC",
        "VEC_TABLE": "2", "OUT_UNITS": "AU-D", "CSV_FORMAT": "YES",
    })
    text = urllib.request.urlopen(url, timeout=40).read().decode("utf-8", "ignore")
    block = text.split("$$SOE")[1].split("$$EOE")[0]
    parts = [p.strip() for p in block.strip().split(",")]
    return float(parts[2]), float(parts[3]), float(parts[4])


def main() -> int:
    birth = json.loads((ROOT / "birth.json").read_text(encoding="utf-8"))
    jd = build_subject(birth).julian_day
    out = {"_jd": jd, "_source": "JPL Horizons VECTORS, geocentric ecliptic J2000"}
    for name, (body, meaning) in BODIES.items():
        x, y, z = horizons_vectors(body, jd)
        lon = math.degrees(math.atan2(y, x))
        lon = (lon + 50.288 / 3600 * (jd - 2451545.0) / 365.25) % 360  # J2000 -> ecliptic of date
        lat = math.degrees(math.atan2(z, math.hypot(x, y)))
        out[name] = {"body": body, "lon": round(lon, 4), "lat": round(lat, 4),
                     "dist_au": round(math.sqrt(x * x + y * y + z * z), 4), "meaning": meaning}
        print(f"  {name:10} {body:6} lon {lon:8.3f}  lat {lat:6.3f}")
        time.sleep(0.4)
    CACHE.write_text(json.dumps(out, indent=1), encoding="utf-8")
    print(f"-> {CACHE.relative_to(ROOT)} ({len(BODIES)} bodies)")
    return 0


if __name__ == "__main__":
    sys.exit(main())

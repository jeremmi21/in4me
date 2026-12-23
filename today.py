"""What is touching the chart today.

Usage: python today.py [YYYY-MM-DD]
The clock is read here, in the entry point, and nowhere in compute/.
"""
from __future__ import annotations

import json
import sys
from datetime import datetime, timezone
from pathlib import Path

from compute import transits

ROOT = Path(__file__).parent
SIGN = {"Ari": "Aries", "Tau": "Taurus", "Gem": "Gemini", "Can": "Cancer", "Leo": "Leo",
        "Vir": "Virgo", "Lib": "Libra", "Sco": "Scorpio", "Sag": "Sagittarius",
        "Cap": "Capricorn", "Aqu": "Aquarius", "Pis": "Pisces"}


def main(argv: list[str]) -> int:
    birth = json.loads((ROOT / "birth.json").read_text(encoding="utf-8"))
    if argv:
        when = datetime.fromisoformat(argv[0]).replace(hour=12, tzinfo=timezone.utc)
    else:
        when = datetime.now(timezone.utc)

    sky = transits.chart_at(birth, when)
    found = transits.hits(birth, when)
    keyed = transits.meanings([f"astro.{h['natal']}.sign" for h in found])

    print(f"{when:%Y-%m-%d %H:%M UTC}  ·  {birth['name']}")
    sky_sun = sky.sun.model_dump()
    print(f"  sky: Sun {sky_sun['position']:.2f} {sky_sun['sign']}  "
          f"Moon {sky.moon.model_dump()['position']:.2f} {sky.moon.model_dump()['sign']}")
    if not found:
        print("  no transits within orb today")
        return 0

    def line(h, with_text):
        retro = " R" if h["retrograde"] else ""
        print(f"  {h['transit'].capitalize() + retro:<11}{h['aspect']:<11}natal "
              f"{h['natal'].replace('_', ' '):<22}orb {h['orb']:>5.2f}°")
        if with_text:
            text = keyed.get(f"astro.{h['natal']}.sign")
            if text:
                print(f"       {text}")

    slow = [h for h in found if h["transit"] not in ("moon", "sun", "mercury", "venus", "mars")]
    fast = [h for h in found if h["transit"] in ("sun", "mercury", "venus", "mars")]
    moon = [h for h in found if h["transit"] == "moon"]

    if slow:
        print(f"\n  standing — active for days to months ({len(slow)})")
        for h in slow:
            line(h, True)
    if fast:
        print(f"\n  passing — active for a day or two ({len(fast)})")
        for h in fast:
            line(h, False)
    if moon:
        print(f"\n  lunar — changes within hours ({len(moon)})")
        for h in moon:
            line(h, False)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

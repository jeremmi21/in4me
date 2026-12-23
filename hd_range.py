"""What Human Design can say when the birth time is unknown: sample the whole day.

Every minute the sky moves; a 10-minute grid gives 144 possible charts, and their
distribution says which Type/Profile/Authority are even possible. Nothing is guessed:
the output is a set of outcomes, not a pick.
"""
from __future__ import annotations

import json
import sys
from collections import Counter
from pathlib import Path

from compute import hd

ROOT = Path(__file__).parent


def main(argv: list[str]) -> int:
    step = int(argv[0]) if argv else 10
    birth = json.loads((ROOT / "birth.json").read_text(encoding="utf-8"))
    if birth["time_precision"] != "unknown":
        print("time is known — just run build_kb.py; this is for the unknown-time case")
        return 1

    types, authorities, profiles, definitions = Counter(), Counter(), Counter(), Counter()
    seq: list[tuple[int, str]] = []
    samples = 0
    for minutes in range(0, 1440, step):
        rows = hd.rows_at(hd.jd_for(birth, minutes // 60, minutes % 60), "possible")
        values = {r["key"]: r["value"] for r in rows}
        types[values["hd.type"]] += 1
        authorities[values["hd.authority"]] += 1
        profiles[values["hd.profile"]] += 1
        seq.append((minutes, values["hd.profile"]))
        definitions[values["hd.definition"]] += 1
        samples += 1

    def show(label: str, counter: Counter, limit: int = 6) -> None:
        print(f"  {label:12}", end="")
        parts = [f"{name} {count / samples:.0%}" for name, count in counter.most_common(limit)]
        print("  |  ".join(parts) + (f"  (+{len(counter) - limit} more)" if len(counter) > limit else ""))

    print(f"{birth['name']}  {birth['date']}  {birth['city']}  "
          f"[{samples} samples, {step}-minute grid]")
    show("Type", types)
    show("Authority", authorities)
    show("Profile", profiles)
    show("Definition", definitions)

    runs: list[list] = []
    for minutes, profile in seq:
        if runs and runs[-1][2] == profile:
            runs[-1][1] = minutes
        else:
            runs.append([minutes, minutes, profile])
    print("  Profile by time of day:")
    for start, end, profile in runs:
        print(f"    {start // 60:02d}:{start % 60:02d}-{end // 60:02d}:{end % 60:02d}  {profile}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

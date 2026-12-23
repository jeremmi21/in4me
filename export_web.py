"""Export the knowledge base as the static webview's data file.

Writes out/web/: data.json, the two SVGs, and copies of index.html, app.js, styles.css, fonts.
Nothing here is stateful; re-run after build_kb.py or a corpus change.
"""
from __future__ import annotations

import json
import re
import shutil
import sqlite3
import sys
from datetime import date, datetime, timezone
from pathlib import Path

from compute import calendar, transits

ROOT = Path(__file__).parent
SRC = ROOT / "web"
OUT = ROOT / "out" / "web"
DB = ROOT / "kb.sqlite"

THEMES = [
    {"id": "work", "title": "Work", "note": "the 10th and 6th, Saturn, and the month pillar",
     "keys": ["astro.house.10.cusp", "astro.house.6.cusp", "astro.saturn.sign",
              "astro.saturn.house", "hd.center.throat", "hd.type", "bazi.pillar.month"]},
    {"id": "partnership", "title": "Partnership", "note": "the 7th, Venus, Juno, and the authority that decides",
     "keys": ["astro.house.7.cusp", "astro.venus.sign", "astro.venus.house", "asteroid.juno",
              "hd.authority", "bazi.ten_god.year"]},
    {"id": "money", "title": "Money", "note": "2nd and 8th houses, the matrix's right arcana, metal in BaZi",
     "keys": ["astro.house.2.cusp", "astro.house.8.cusp", "matrix.right.arcana",
              "bazi.element.metal", "num.life_path", "astro.pluto.house"]},
    {"id": "body", "title": "Body", "note": "the 1st, the Moon, and the centres that run energy",
     "keys": ["astro.ascendant.sign", "astro.house.1.cusp", "astro.moon.sign",
              "hd.center.sacral", "hd.center.spleen", "hd.definition"]},
    {"id": "mind", "title": "Mind", "note": "Mercury, the Head and Ajna, and how the name counts",
     "keys": ["astro.mercury.sign", "astro.mercury.house", "hd.center.ajna", "hd.center.head",
              "num.expression", "matrix.top.arcana"]},
]


def _tidy(name: str) -> str:
    name = name.replace("Hexagram for ", "")
    return name[0].upper() + name[1:]


def main() -> int:
    if not DB.exists():
        print("no kb.sqlite — run: python build_kb.py")
        return 1
    conn = sqlite3.connect(DB)
    birth = json.loads(conn.execute("SELECT doc FROM birth").fetchone()[0])

    meanings: dict[str, list] = {}
    for key, text, author, status in conn.execute(
            "SELECT factor_key, text, author, status FROM meaning "
            "ORDER BY factor_key, status DESC, author"):
        meanings.setdefault(key, []).append({"t": text, "a": author, "st": status})

    factors, counts = [], {}
    for system, key, raw, conf in conn.execute(
            "SELECT system, key, value, confidence FROM factor ORDER BY system, key"):
        counts[system] = counts.get(system, 0) + 1
        factors.append({"k": key, "s": system, "v": json.loads(raw), "c": conf,
                        "m": meanings.get(key, [])})

    readings_doc = json.loads((ROOT / "corpus" / "readings.json").read_text(encoding="utf-8"))
    terms_doc = json.loads((ROOT / "corpus" / "terms.json").read_text(encoding="utf-8"))
    paths_doc = json.loads((ROOT / "corpus" / "paths.json").read_text(encoding="utf-8"))
    hexagrams = json.loads((ROOT / "corpus" / "hexagrams.json").read_text(encoding="utf-8"))
    atoms = json.loads((ROOT / "corpus" / "atoms.json").read_text(encoding="utf-8"))
    present = {f["k"] for f in factors}
    readings = [{**r, "sources": [k for k in r["sources"] if k in present]}
                for r in readings_doc["readings"]]
    themes = [{"id": t["id"], "title": t["title"], "note": t["note"],
               "keys": [k for k in t["keys"] if k in present]} for t in THEMES]

    gates = []
    active_by_gate: dict[int, list] = {}
    for f in factors:
        if not f["k"].startswith("hd.gate."):
            continue
        number = int(str(f["v"]).split(".")[0])
        layer = "conscious" if f["k"].split(".")[2] == "p" else "unconscious"
        active_by_gate.setdefault(number, []).append({
            "key": f["k"], "layer": layer, "line": str(f["v"]).split(".")[1],
            "body": f["k"].split(".")[3],
        })
    for n in range(1, 65):
        entry = atoms.get("gates", {}).get(str(n), {})
        gates.append({
            "n": n,
            "classical": _tidy(hexagrams["hexagrams"][str(n)]),
            "behaviour": entry.get("behaviour"),
            "hd_name": entry.get("name"),
            "tags": entry.get("tags", []),
            "active": active_by_gate.get(n, []),
        })

    def appears(match: dict, f: dict) -> bool:
        if "matches" in match:
            return any(appears(m, f) for m in match["matches"])
        value = str(match.get("value", ""))
        got = str(f["v"])
        if "key_regex" in match:
            return re.fullmatch(match["key_regex"], f["k"]) is not None
        if "key_prefix" in match:
            if not f["k"].startswith(match["key_prefix"]):
                return False
            return not value or got == value
        if "key_contains" in match:
            return match["key_contains"] in f["k"]
        if "contains" in match:
            if match["contains"] not in f["k"]:
                return False
            return got.split(".")[0] == value
        if "key" in match:
            if f["k"] != match["key"]:
                return False
            return not value or got == value
        if "suffix" in match:
            if not f["k"].endswith(match["suffix"]):
                return False
            if match["suffix"].endswith("gate"):
                return got.split(".")[0] == value
            return got == value
        return False

    terms = []
    for term in terms_doc["terms"]:
        entry = {k: v for k, v in term.items() if k != "match"}
        entry["appearances"] = [f["k"] for f in factors if appears(term["match"], f)]
        terms.append(entry)

    known_terms = {t["id"]: t for t in terms}
    known_readings = {r["id"]: r for r in readings}
    paths = []
    for path in paths_doc["paths"]:
        steps = []
        for step in path["steps"]:
            if "term" in step and step["term"] in known_terms:
                term = known_terms[step["term"]]
                steps.append({"type": "term", "id": term["id"], "title": term["title"],
                              "note": step.get("note", ""), "sub": term["kind"]})
            elif "gate" in step:
                steps.append({"type": "gate", "id": str(step["gate"]),
                              "title": f"Gate {step['gate']}", "note": step.get("note", ""),
                              "sub": "gate"})
            elif "reading" in step and step["reading"] in known_readings:
                item = known_readings[step["reading"]]
                steps.append({"type": "reading", "id": item["id"], "title": item["title"],
                              "note": step.get("note", ""), "sub": "essay"})
        paths.append({"id": path["id"], "title": path["title"],
                      "subtitle": path.get("subtitle", ""), "steps": steps})

    when = datetime.now(timezone.utc)
    sky = transits.chart_at(birth, when)
    contacts = transits.hits(birth, when)
    cal = calendar.events(when.date())
    by_contact = {}
    for e in sorted(cal, key=lambda e: abs(
            (date.fromisoformat(e["exact"]) - when.date()).days)):
        by_contact.setdefault((e["transit"], e["aspect"], e["natal"]), e)
    groups = {"standing": [], "passing": [], "lunar": []}
    for c in contacts:
        hit = by_contact.get((c["transit"], c["aspect"], c["natal"]))
        c["exact"] = hit["exact"] if hit else None
        c["exactOrb"] = hit["exact_orb"] if hit else None
        c["window"] = [hit["start"], hit["end"]] if hit else None
        if c["transit"] == "moon":
            groups["lunar"].append(c)
        elif c["transit"] in ("sun", "mercury", "venus", "mars"):
            groups["passing"].append(c)
        else:
            groups["standing"].append(c)

    data = {
        "person": birth,
        "generated": when.strftime("%Y-%m-%d %H:%M UTC"),
        "counts": counts,
        "factors": factors,
        "themes": themes,
        "readings": readings,
        "calendar": {"from": when.date().isoformat(), "events": cal},
        "gates": gates,
        "terms": terms,
        "paths": paths,
        "today": {
            "date": when.strftime("%Y-%m-%d"),
            "sun": {"pos": sky.sun.model_dump()["position"], "sign": sky.sun.model_dump()["sign"]},
            "moon": {"pos": sky.moon.model_dump()["position"], "sign": sky.moon.model_dump()["sign"]},
            "groups": groups,
        },
    }

    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "data.json").write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
    for name in ("index.html", "app.js", "styles.css", "cursor-test.html"):
        shutil.copy2(SRC / name, OUT / name)
    if (ROOT / "teach").exists():
        shutil.copytree(ROOT / "teach", OUT / "teach", dirs_exist_ok=True)
    if (SRC / "fonts").exists():
        shutil.copytree(SRC / "fonts", OUT / "fonts", dirs_exist_ok=True)
    wheel = "wheel-light.svg" if (ROOT / "out" / "wheel-light.svg").exists() else "wheel.svg"
    if (ROOT / "out" / wheel).exists():
        shutil.copy2(ROOT / "out" / wheel, OUT / "wheel.svg")
    mp = "map-light.svg" if (ROOT / "out" / "map-light.svg").exists() else "map.svg"
    if (ROOT / "out" / mp).exists():
        shutil.copy2(ROOT / "out" / mp, OUT / "map.svg")

    print(f"-> out/web ({len(factors)} factors, {sum(len(v) for v in meanings.values())} meanings, "
          f"{len(contacts)} contacts)")
    return 0


if __name__ == "__main__":
    sys.exit(main())

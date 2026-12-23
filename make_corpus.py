"""Compose a meaning for every factor that can carry one.

Atomic glosses live in corpus/atoms.json; this script joins them into the factor keys
actually present in kb.sqlite and writes corpus/generated.jsonl. Coordinates, cusps as
numbers, gate lines and metadata are deliberately left without text: a meaning for
"astro.sun.abs_pos = 188.52" would be noise.
"""
from __future__ import annotations

import json
import sqlite3
import sys
from pathlib import Path

ROOT = Path(__file__).parent
DB = ROOT / "kb.sqlite"
OUT = ROOT / "corpus" / "generated.jsonl"

SIGN_NAME = {"Ari": "Aries", "Tau": "Taurus", "Gem": "Gemini", "Can": "Cancer", "Leo": "Leo",
             "Vir": "Virgo", "Lib": "Libra", "Sco": "Scorpio", "Sag": "Sagittarius",
             "Cap": "Capricorn", "Aqu": "Aquarius", "Pis": "Pisces"}
NUM_LABEL = {"life_path": "Life path", "birthday": "Birthday", "expression": "Expression",
             "soul_urge": "Soul urge", "personality": "Personality", "maturity": "Maturity",
             "personal_year": "Personal year"}
POINT_NAME = {"true_north_lunar_node": "North Node", "true_south_lunar_node": "South Node",
              "mean_lilith": "Lilith", "white_moon": "Selena", "mean_priapus": "Priapus"}


def cap(text: str) -> str:
    return text[:1].upper() + text[1:]


def ordinal(n: int) -> str:
    return f"{n}{'th' if 11 <= n <= 13 else {1: 'st', 2: 'nd', 3: 'rd'}.get(n % 10, 'th')}"


def compose(key: str, value, atoms: dict) -> str | None:
    parts = key.split(".")

    if parts[0] == "astro" and len(parts) == 3 and parts[2] in ("sign", "house", "retrograde"):
        point = POINT_NAME.get(parts[1], cap(parts[1]))
        fn = atoms["planets"].get(parts[1])
        if not fn:
            return None
        if parts[2] == "sign":
            # the sign's story lives in its term; repeating it here was the redundancy
            return f"{point} in {SIGN_NAME.get(value, value)}: {fn}."
        if parts[2] == "house":
            house = house_index(value)
            return f"{point} in the {ordinal(house)} house: {fn}."
        return f"{point} retrograde: {fn} turned inward; the function is revised before it is used outward."

    if parts[0] == "astro" and parts[1] == "house" and len(parts) == 4:
        sign = SIGN_NAME.get(value["sign"], value["sign"])
        n = int(parts[2])
        return (f"{sign} on the {ordinal(n)} cusp: "
                f"{atoms['signs'][value['sign']]}.")

    if parts[0] == "astro" and parts[1] == "aspect":
        a, b, kind = parts[2].split("|")
        a_core = atoms["planet_core"].get(a.lower())
        b_core = atoms["planet_core"].get(b.lower())
        verb = atoms["aspects"].get(kind)
        if not (a_core and b_core and verb):
            return None
        return f"{a} {kind} {b}: {a_core} meets {b_core}."

    if parts[0] == "asteroid":
        name = parts[1]
        gloss = atoms["asteroids"].get(name)
        if not gloss:
            return None
        if len(parts) == 3:
            house = house_index(value)
            return f"{cap(name)} in the {ordinal(house)} house: {gloss}."
        return f"{cap(name)}: {gloss}."

    if key == "hd.type":
        return atoms["hd_types"].get(value)
    if key == "hd.profile":
        return atoms["hd_profiles"].get(value)
    if key == "hd.authority":
        return atoms["hd_authorities"].get(value)
    if key == "hd.definition":
        return atoms["hd_definitions"].get(value)
    if parts[0] == "hd" and parts[1] == "center":
        entry = atoms["hd_centers"].get(parts[2])
        if not entry:
            return None
        name, defined_text, open_text = entry
        if value == "defined":
            return f"{name} defined: {defined_text}."
        return f"{name} open: {open_text}."

    if parts[0] == "hd" and parts[1] == "gate" and len(parts) == 4:
        layer = "Conscious" if parts[2] == "p" else "Unconscious"
        gate, line = str(value).split(".")
        body = atoms["hd_bodies"].get(parts[3])
        line_text = atoms["lines"].get(line)
        if not (body and line_text):
            return None
        name = atoms["hd_body_names"].get(parts[3], cap(parts[3]))
        archetype = atoms["gates"].get(gate, {})
        classical = archetype.get("classical", "").replace("Hexagram for ", "")
        gate_text = (
            f" Gate {gate}, {classical} (I Ching). Behavioural reading, unsourced: "
            f"{archetype['behaviour']}." if archetype else "")
        return (f"{layer} {name} at Gate {gate}, line {line}. Function: {body}. "
                f"Line character: {line_text}.{gate_text}")

    if key == "hd.channels":
        return ("Defined channels: " + ", ".join(value) +
                ". Each pair is one fixed function; it cannot be switched off, only worked with.")

    if parts[0] == "bazi":
        if key == "bazi.day_master":
            return (f"{value['polarity']} {value['element']} day master: "
                    f"{atoms['bazi_elements'][value['element']]}. You are read as this element "
                    f"against every other stem in the chart.")
        if key == "bazi.strength":
            return (f"Day master {value['label']} (support {value['support_ratio']:.0%}): "
                    f"{atoms['bazi_strength'][value['label']]}.")
        if parts[1] == "pillar" and len(parts) == 3:
            return (f"{parts[2].capitalize()} pillar {value['stem']} over {value['branch']} "
                    f"({value['animal']}): {atoms['bazi_pillars'][parts[2]]}. "
                    f"Na Yin {value['na_yin']}.")
        if parts[1] == "element" and len(parts) == 3:
            return (f"{parts[2].capitalize()} {value:g}: {atoms['bazi_elements'][parts[2].capitalize()]}.")
        if parts[1] == "ten_god" and len(parts) == 3:
            gloss = atoms["bazi_gods"].get(value["en"])
            if not gloss:
                return None
            return f"{parts[2].capitalize()} pillar ten god {value['en']}: {gloss}."
        if parts[1] == "luck" and len(parts) == 3 and parts[2] != "start_age" and parts[2] != "direction":
            return (f"Luck pillar {value['stem']} {value['branch']}, "
                    f"{value['start_year']} to {value['start_year'] + 10}, "
                    f"ages {value['age_start']:.0f}-{value['age_end']:.0f}: "
                    f"{atoms['bazi_gods'].get(value['ten_god'].get('en'), 'a period with its own element')}.")
        if key == "bazi.zodiac":
            return f"Year animal {value}: the social mask the year is read through."

    if parts[0] == "matrix" and len(parts) == 3:
        pos = parts[1]
        arcana = atoms["arcana"].get(str(value)) if parts[2] == "arcana" else None
        if parts[2] == "name":
            match = [text for text in atoms["arcana"].values()
                     if text.lower().startswith(str(value).lower() + ":")]
            if not match:
                return None
            return (f"{value} at the {pos}: {match[0].split(': ', 1)[1]}. "
                    f"This position is {atoms['matrix_positions'][pos]}.")
        if arcana:
            return f"Arcana {value} at the {pos}: {arcana}. This position is {atoms['matrix_positions'][pos]}."
        return None

    if parts[0] == "num" and len(parts) == 2:
        gloss = atoms["numbers"].get(str(value))
        label = NUM_LABEL.get(parts[1])
        if gloss and label:
            return f"{label} {value}: {gloss}."
    return None


def house_index(value: str) -> int:
    return ["First", "Second", "Third", "Fourth", "Fifth", "Sixth", "Seventh", "Eighth",
            "Ninth", "Tenth", "Eleventh", "Twelfth"].index(
        str(value).split("_")[0]) + 1


def main() -> int:
    if not DB.exists():
        print("no kb.sqlite — run: python build_kb.py")
        return 1
    atoms = json.loads((ROOT / "corpus" / "atoms.json").read_text(encoding="utf-8"))
    conn = sqlite3.connect(DB)
    rows = conn.execute("SELECT key, value FROM factor ORDER BY key").fetchall()
    authored = {r[0] for r in conn.execute(
        "SELECT DISTINCT factor_key FROM meaning WHERE author != 'corpus'")}
    conn.execute("DELETE FROM meaning WHERE author = 'corpus'")
    conn.commit()

    lines, covered, skipped = [], 0, 0
    for key, raw in rows:
        if key in authored:
            skipped += 1
            continue
        text = compose(key, json.loads(raw), atoms)
        if not text:
            skipped += 1
            continue
        covered += 1
        lines.append(json.dumps({"factor_key": key, "author": "corpus",
                                 "status": "draft", "text": text}))
    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"composed {covered} meanings for {len(rows)} factors "
          f"({skipped} are coordinates or metadata) -> {OUT.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

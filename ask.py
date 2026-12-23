"""Ask: build the evidence bundle for a question. Retrieval only — the writing is a separate act.

    python ask.py "how do I feel safe in intimacy"

Writes out/ask/<slug>.json and prints what was found: factors ranked by the words in the
question, their meanings, the houses and gates those factors point at, and any transit
currently touching them. An answer is written against this bundle, never without it.
"""
from __future__ import annotations

import json
import re
import sqlite3
import sys
from pathlib import Path

ROOT = Path(__file__).parent
DB = ROOT / "kb.sqlite"
OUT = ROOT / "out" / "ask"

SYSTEM_WORDS = {
    "astro": ["house", "sign", "planet", "chart", "natal", "aspect"],
    "hd": ["gate", "channel", "center", "centre", "authority", "profile", "generator",
           "projector", "manifestor", "reflector", "sacral", "bodygraph"],
    "bazi": ["element", "pillar", "wood", "fire", "earth", "metal", "water", "luck", "day master"],
    "matrix": ["arcana", "matrix", "destiny"],
    "numerology": ["number", "life path", "expression", "soul", "personality"],
    "asteroid": ["asteroid", "eros", "psyche", "echo", "narcissus", "juno", "sappho", "karma"],
}


def slug(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")[:60] or "question"


def search(conn, terms: list[str]) -> list[tuple[str, float]]:
    if not terms:
        return []
    query = " OR ".join(f'"{t}"' for t in terms)
    rows = conn.execute(
        "SELECT f.key, f.system, bm25(factor_fts) FROM factor_fts "
        "JOIN factor f ON f.key = factor_fts.key WHERE factor_fts MATCH ? "
        "ORDER BY bm25(factor_fts) LIMIT 40", (query,)).fetchall()
    return [(key, -score) for key, _system, score in rows]


def bundle(question: str) -> dict:
    conn = sqlite3.connect(DB)
    words = [w for w in re.findall(r"[a-z]{3,}", question.lower())
             if w not in {"the", "how", "why", "and", "for", "with", "does", "what", "when",
                          "feel", "feeling", "about", "have", "that", "this"}]

    hits = search(conn, words)

    # gates carry the behavioural language; match their tags to the question
    atoms = json.loads((ROOT / "corpus" / "atoms.json").read_text(encoding="utf-8"))
    tagged = {int(number) for number, entry in atoms["gates"].items()
              if set(entry["tags"]) & set(words)}
    for key, raw in conn.execute("SELECT key, value FROM factor WHERE key LIKE 'hd.gate.%'"):
        number = int(json.loads(raw).split(".")[0])
        if number in tagged:
            hits.append((key, 8.0))
    system_hint = []
    for system, vocab in SYSTEM_WORDS.items():
        if any(word in question.lower() for word in vocab):
            system_hint.append(system)

    scored = []
    for key, rank in hits:
        system = key.split(".")[0]
        boost = 3.0 if system in system_hint else 0.0
        scored.append({"key": key, "system": system, "score": round(rank + boost, 3)})
    scored.sort(key=lambda item: -item["score"])
    picked = scored[:24]

    for item in picked:
        row = conn.execute("SELECT value, confidence FROM factor WHERE key = ?", (item["key"],)).fetchone()
        item["value"] = json.loads(row[0]) if row else None
        item["confidence"] = row[1] if row else None
        item["meanings"] = [{"text": t, "status": s, "author": a} for t, s, a in conn.execute(
            "SELECT text, status, author FROM meaning WHERE factor_key = ? "
            "ORDER BY status = 'approved' DESC, author", (item["key"],))]

    linked_houses = sorted({k.split(".")[2] for k, _ in hits
                            if k.startswith("astro.house.") and len(k.split(".")) > 2})
    gates = sorted({json.loads(v).split(".")[0] for k, v in conn.execute(
        "SELECT key, value FROM factor WHERE key LIKE 'hd.gate.%'") if k in {i["key"] for i in picked}})

    today = json.loads((ROOT / "out" / "web" / "data.json").read_text(encoding="utf-8"))["today"]         if (ROOT / "out" / "web" / "data.json").exists() else None
    contacts = []
    if today:
        picked_keys = {i["key"] for i in picked}
        for group in today["groups"].values():
            for c in group:
                if f"astro.{c['natal']}.sign" in picked_keys or f"astro.{c['natal']}.house" in picked_keys:
                    contacts.append(c)

    return {
        "question": question,
        "terms": words,
        "systems": system_hint,
        "houses": linked_houses,
        "gates": gates,
        "factors": picked,
        "contacts": contacts,
    }


def main(argv: list[str]) -> int:
    if not DB.exists():
        print("no kb.sqlite — run: python build_kb.py")
        return 1
    question = " ".join(argv) or "how do I feel safe"
    data = bundle(question)
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / f"{slug(question)}.json"
    path.write_text(json.dumps(data, indent=1, ensure_ascii=False), encoding="utf-8")

    print(f"Q: {question}")
    print(f"terms: {', '.join(data['terms']) or '-'}  ·  systems hinted: {', '.join(data['systems']) or '-'}")
    print(f"factors: {len(data['factors'])}  ·  houses: {len(data['houses'])}  ·  gates: {len(data['gates'])}  ·  live contacts: {len(data['contacts'])}")
    for item in data["factors"][:10]:
        text = (item["meanings"][0]["text"] if item["meanings"] else "")[:88]
        print(f"  {item['key']:38} {str(item['value'])[:28]:30} {text}")
    if data["contacts"]:
        print("  live:")
        for c in data["contacts"][:6]:
            print(f"    {c['transit']} {c['aspect']} {c['natal']} — exact {c.get('exact')}")
    print(f"-> {path.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

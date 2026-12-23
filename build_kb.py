"""birth.json -> every system -> kb.sqlite. Offline. Delete kb.sqlite and re-run to rebuild facts.

Meanings are never touched here: only approved meaning rows survive a rebuild.
"""
from __future__ import annotations

import json
import sqlite3
import sys
from pathlib import Path

from compute import asteroids, astro, bazi, hd, matrix, numerology

ROOT = Path(__file__).parent
DB = ROOT / "kb.sqlite"

SCHEMA = """
DROP TABLE IF EXISTS factor_fts;
CREATE TABLE IF NOT EXISTS birth (id INTEGER PRIMARY KEY CHECK (id = 1), doc TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS factor (
  system TEXT NOT NULL, key TEXT NOT NULL, value TEXT NOT NULL,
  source TEXT NOT NULL, confidence TEXT NOT NULL,
  PRIMARY KEY (system, key)
);
CREATE TABLE IF NOT EXISTS meaning (
  factor_key TEXT NOT NULL, text TEXT NOT NULL, author TEXT NOT NULL,
  status TEXT NOT NULL DEFAULT 'draft', updated_at TEXT,
  PRIMARY KEY (factor_key, author)
);
CREATE VIRTUAL TABLE factor_fts USING fts5(key, text, tokenize='porter unicode61');
"""


def build(birth: dict) -> list[dict]:
    rows = []
    rows += astro.factors(birth)
    rows += asteroids.factors(birth)
    rows += bazi.factors(birth)
    rows += hd.factors(birth)
    rows += matrix.factors(birth)
    rows += numerology.factors(birth)
    return rows


def write_db(birth: dict, rows: list[dict]) -> None:
    conn = sqlite3.connect(DB)
    conn.executescript(SCHEMA)
    conn.execute("INSERT OR REPLACE INTO birth (id, doc) VALUES (1, ?)", (json.dumps(birth),))
    conn.execute("DELETE FROM factor")
    conn.execute("DELETE FROM factor_fts")
    conn.executemany(
        "INSERT OR REPLACE INTO factor (system, key, value, source, confidence) VALUES (?,?,?,?,?)",
        [(r["system"], r["key"], json.dumps(r["value"]), r["source"], r["confidence"]) for r in rows],
    )
    approved = dict(conn.execute(
        "SELECT factor_key, group_concat(text, ' ') FROM meaning GROUP BY factor_key"))
    conn.executemany(
        "INSERT INTO factor_fts (key, text) VALUES (?, ?)",
        [(r["key"], approved.get(r["key"], "")) for r in rows],
    )
    conn.commit()
    conn.close()


def main() -> int:
    birth = json.loads((ROOT / "birth.json").read_text(encoding="utf-8"))
    rows = build(birth)
    write_db(birth, rows)

    by_key = {r["key"]: r["value"] for r in rows}
    systems = {}
    for r in rows:
        systems[r["system"]] = systems.get(r["system"], 0) + 1

    print(f"{birth['name']}  {birth['date']} {birth['time']}  {birth['city']}  "
          f"[{birth['time_precision']} time]")
    def sign(point):
        return by_key.get(f"astro.{point}.sign_range") or by_key.get(f"astro.{point}.sign", "-")

    print(f"  astro  : Sun {sign('sun')}  Moon {sign('moon')}  Asc {sign('ascendant')}  "
          f"({systems.get('astro', 0)})")
    print(f"  hd     : {by_key.get('hd.type', '-')} {by_key.get('hd.profile', '')} "
          f"{by_key.get('hd.authority', '')} ({systems.get('hd', 0)})")
    print(f"  astro. : {systems.get('asteroid', 0)} asteroid factors")
    pillars = [by_key.get(f"bazi.pillar.{p}") for p in ("year", "month", "day", "hour")]
    if any(pillars):
        print("  bazi   : " + " ".join(
            f"{p['stem']}-{p['branch']}" for p in pillars if p) +
            f"  day master {by_key.get('bazi.day_master', {}).get('element', '-')}")
    print(f"  matrix : centre {by_key.get('matrix.centre.name', '-')} ({systems.get('matrix', 0)})")
    print(f"  numer. : life path {by_key.get('num.life_path', '-')} "
          f"({systems.get('numerology', 0)})")
    print(f"  -> {DB.name}: {len(rows)} factors")
    return 0


if __name__ == "__main__":
    sys.exit(main())

"""Load authored meanings into kb.sqlite. Never touches computed facts.

corpus/*.jsonl, one object per line:
  {"factor_key": "...", "author": "...", "status": "draft|approved", "text": "..."}
Re-ingesting the same author+key replaces the text; no meaning is ever deleted by a rebuild.
"""
from __future__ import annotations

import json
import sqlite3
import sys
from pathlib import Path

ROOT = Path(__file__).parent
DB = ROOT / "kb.sqlite"


def main() -> int:
    if not DB.exists():
        print("no kb.sqlite — run: python build_kb.py")
        return 1
    conn = sqlite3.connect(DB)
    known = {row[0] for row in conn.execute("SELECT key FROM factor")}
    loaded = missed = 0
    for path in sorted((ROOT / "corpus").glob("*.jsonl")):
        for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            if not line.strip():
                continue
            entry = json.loads(line)
            if entry["factor_key"] not in known:
                print(f"  {path.name}:{number} unknown factor {entry['factor_key']!r} — skipped")
                missed += 1
                continue
            conn.execute(
                "INSERT INTO meaning (factor_key, text, author, status, updated_at) "
                "VALUES (?, ?, ?, ?, ?) "
                "ON CONFLICT (factor_key, author) DO UPDATE SET "
                "text = excluded.text, status = excluded.status, updated_at = excluded.updated_at",
                (entry["factor_key"], entry["text"], entry["author"],
                 entry.get("status", "draft"), entry.get("updated_at")))
            loaded += 1
    conn.execute("DELETE FROM factor_fts")
    indexed = list(conn.execute(
        "SELECT f.key, group_concat(m.text, ' ') FROM factor f "
        "LEFT JOIN meaning m ON m.factor_key = f.key GROUP BY f.key"))
    conn.executemany("INSERT INTO factor_fts (key, text) VALUES (?, ?)",
                     [(key, text or "") for key, text in indexed])
    conn.commit()
    conn.close()
    print(f"meanings: {loaded} loaded, {missed} skipped")
    return 0


if __name__ == "__main__":
    sys.exit(main())

"""Read the knowledge base. `all` lists every factor with its meanings; other words search."""
from __future__ import annotations

import json
import sqlite3
import sys
from pathlib import Path

DB = Path(__file__).parent / "kb.sqlite"


def meanings(conn, key: str) -> list[tuple[str, str, str]]:
    return conn.execute(
        "SELECT text, author, status FROM meaning WHERE factor_key = ? ORDER BY status, author",
        (key,)).fetchall()


def main(argv: list[str]) -> int:
    if not DB.exists():
        print("no kb.sqlite — run: python build_kb.py")
        return 1
    conn = sqlite3.connect(DB)

    if not argv or argv[0] == "all":
        authored = {row[0] for row in conn.execute("SELECT DISTINCT factor_key FROM meaning")}
        for system in ("astro", "hd", "asteroid", "bazi", "matrix", "numerology"):
            rows = conn.execute(
                "SELECT key, value, confidence FROM factor WHERE system = ? ORDER BY key",
                (system,)).fetchall()
            print(f"[{system}] {len(rows)}")
            for key, value, conf in rows:
                flag = "" if conf == "high" else f"  ({conf})"
                mark = "*" if key in authored else " "
                print(f" {mark}{key:38} {value}{flag}")
                for text, author, status in meanings(conn, key):
                    print(f"      [{status}/{author}] {text}")
        print("\n* = has a meaning")
        return 0

    query = " ".join(f'"{token}"' for token in " ".join(argv).split())
    rows = conn.execute(
        "SELECT f.key, f.value FROM factor_fts x JOIN factor f ON f.key = x.key "
        "WHERE factor_fts MATCH ? ORDER BY rank LIMIT 20",
        (query,)).fetchall()
    if not rows:
        print(f"nothing matches {' '.join(argv)!r}")
        return 0
    for key, value in rows:
        print(f"{key} = {value}")
        for text, author, status in meanings(conn, key):
            print(f"    [{status}/{author}] {text}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

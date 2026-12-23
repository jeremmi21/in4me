"""Pythagorean numerology. Pure arithmetic, no clock: personal year needs an explicit year."""
from __future__ import annotations

import unicodedata

MASTER = {11, 22, 33}
VOWELS = set("AEIOU")
# shortcut: Y always counts as a consonant; revisit only if a reading needs the vowel-Y rule
LETTERS = {
    **dict(zip("ABCDEFGHI", range(1, 10))),
    **dict(zip("JKLMNOPQR", range(1, 10))),
    **dict(zip("STUVWXYZ", range(1, 9))),
}


def reduce(n: int) -> int:
    while n > 9 and n not in MASTER:
        n = sum(int(d) for d in str(n))
    return n


def _letters(name: str, keep: str) -> int:
    return sum(LETTERS[c] for c in name.upper() if c in LETTERS and c in keep)


def factors(birth, year: int | None = None) -> list[dict]:
    name = "".join(c for c in unicodedata.normalize("NFKD", birth["name"])
                   if not unicodedata.combining(c))
    unknown = sorted({c for c in name if c.isalpha() and c.upper() not in LETTERS})
    if unknown:
        raise ValueError(f"numerology: letters outside A-Z: {''.join(unknown)}")
    y, m, d = (int(x) for x in birth["date"].split("-"))
    life_path = reduce(sum(int(c) for c in birth["date"] if c.isdigit()))
    expression = reduce(_letters(name, "ABCDEFGHIJKLMNOPQRSTUVWXYZ"))
    soul = reduce(_letters(name, "AEIOU"))
    personality = reduce(_letters(name, "BCDFGHJKLMNPQRSTVWXYZ"))
    rows = [
        ("num.life_path", life_path),
        ("num.birthday", reduce(d)),
        ("num.expression", expression),
        ("num.soul_urge", soul),
        ("num.personality", personality),
        ("num.maturity", reduce(life_path + expression)),
    ]
    if year is not None:
        rows.append(("num.personal_year", reduce(reduce(d) + reduce(m) + reduce(sum(int(c) for c in str(year))))))
    return [{"system": "numerology", "key": k, "value": v, "source": "arithmetic",
             "confidence": "high"} for k, v in rows]


if __name__ == "__main__":
    demo = {"name": "Albert Einstein", "date": "1879-03-14"}
    got = {r["key"]: r["value"] for r in factors(demo, year=2026)}
    assert got["num.life_path"] == reduce(1 + 8 + 7 + 9 + 0 + 3 + 1 + 4), got
    assert got["num.birthday"] == 5 and got["num.personality"] == reduce(
        sum(LETTERS[c] for c in "ALBERTEINSTEIN" if c in "BCDFGHJKLMNPQRSTVWXYZ"))
    print(got)

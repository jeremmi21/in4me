"""Destiny Matrix (22 arcana) from the birth date. Pure arithmetic on day/month/year digits.

Layout implemented is the canonical 4-corner cross:
  left = day, top = month, right = year digits, bottom = left+top+right,
  centre = sum of all four.
The wider 22-position grid (karmic tail, love/money lines, ages) is not implemented yet:
its exact position rules differ between schools, so it waits for a reference chart to check against.
"""
from __future__ import annotations

ARCANA = {
    1: "Magician", 2: "High Priestess", 3: "Empress", 4: "Emperor", 5: "Hierophant",
    6: "Lovers", 7: "Chariot", 8: "Strength", 9: "Hermit", 10: "Wheel of Fortune",
    11: "Justice", 12: "Hanged Man", 13: "Death", 14: "Temperance", 15: "Devil",
    16: "Tower", 17: "Star", 18: "Moon", 19: "Sun", 20: "Judgement", 21: "World",
    22: "Fool",
}


def reduce22(n: int) -> int:
    while n > 22:
        n -= 22
    return n or 22


def factors(birth) -> list[dict]:
    y, m, d = (int(x) for x in birth["date"].split("-"))
    left = reduce22(d)
    top = reduce22(m)
    right = reduce22(sum(int(c) for c in str(y)))
    bottom = reduce22(left + top + right)
    centre = reduce22(left + top + right + bottom)
    points = {"left": left, "top": top, "right": right, "bottom": bottom, "centre": centre}
    rows = []
    for pos, arcana in points.items():
        rows.append({"system": "matrix", "key": f"matrix.{pos}.arcana", "value": arcana,
                     "source": "arithmetic", "confidence": "high"})
        rows.append({"system": "matrix", "key": f"matrix.{pos}.name", "value": ARCANA[arcana],
                     "source": "arithmetic", "confidence": "high"})
    return rows


if __name__ == "__main__":
    demo = {"name": "x", "date": "1879-03-14"}
    got = {r["key"]: r["value"] for r in factors(demo)}
    assert got["matrix.left.arcana"] == 14          # day 14
    assert got["matrix.top.arcana"] == 3            # month 3
    assert got["matrix.right.arcana"] == 3          # 1+8+7+9 = 25 -> 25-22
    assert got["matrix.bottom.arcana"] == 20        # 14+3+3
    assert got["matrix.centre.arcana"] == 18        # 14+3+3+20 = 40 -> 18
    print(got)

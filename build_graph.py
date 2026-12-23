"""Derive the knowledge graph from kb.sqlite. No second store: nodes and edges are a view.

out/graph.json  {nodes:[...], edges:[...]} for a renderer
out/graph.dot   Graphviz source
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
    person = conn.execute("SELECT json_extract(doc, '$.name') FROM birth").fetchone()[0]

    nodes = [{"id": "person", "type": "person", "label": person}]
    edges = []

    for system, in conn.execute("SELECT DISTINCT system FROM factor ORDER BY system"):
        nodes.append({"id": f"system:{system}", "type": "system", "label": system})
        edges.append({"src": "person", "dst": f"system:{system}", "type": "has_system"})

    for system, key, confidence in conn.execute(
            "SELECT system, key, confidence FROM factor ORDER BY system, key"):
        nodes.append({"id": f"factor:{key}", "type": "factor", "label": key,
                      "system": system, "confidence": confidence})
        edges.append({"src": f"system:{system}", "dst": f"factor:{key}", "type": "has_factor"})

    for key, text, author, status in conn.execute(
            "SELECT factor_key, text, author, status FROM meaning ORDER BY factor_key"):
        node = f"meaning:{key}:{author}"
        nodes.append({"id": node, "type": "meaning", "label": text[:60], "status": status})
        edges.append({"src": f"factor:{key}", "dst": node, "type": "interpreted_by"})

    (ROOT / "out").mkdir(exist_ok=True)
    (ROOT / "out" / "graph.json").write_text(
        json.dumps({"nodes": nodes, "edges": edges}, indent=1), encoding="utf-8")

    lines = ["digraph in4me {"]
    for node in nodes:
        shape = {"person": "doublecircle", "system": "box", "factor": "ellipse",
                 "meaning": "note"}[node["type"]]
        lines.append(f'  "{node["id"]}" [label="{node["label"]}", shape={shape}];')
    for edge in edges:
        lines.append(f'  "{edge["src"]}" -> "{edge["dst"]}" [label="{edge["type"]}"];')
    lines.append("}")
    (ROOT / "out" / "graph.dot").write_text("\n".join(lines), encoding="utf-8")

    counts = {}
    for node in nodes:
        counts[node["type"]] = counts.get(node["type"], 0) + 1
    print(f"graph: {counts}  edges {len(edges)}  -> out/graph.json, out/graph.dot")
    return 0


if __name__ == "__main__":
    sys.exit(main())

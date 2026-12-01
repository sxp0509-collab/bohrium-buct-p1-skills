"""Query an edge list (JSON array). Returns original edge records with source evidence."""
import argparse
import json
from pathlib import Path


def select(rows, node=None, relation=None, source=None):
    return [r for r in rows if (node is None or node in (r["from"],r["to"])) and
            (relation is None or r["relation"]==relation) and (source is None or source==r["source_id"])]


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("edges",type=Path)
    p.add_argument("--node")
    p.add_argument("--relation")
    p.add_argument("--source")
    a=p.parse_args()
    rows=json.loads(a.edges.read_text(encoding="utf-8-sig"))
    print(json.dumps(select(rows,a.node,a.relation,a.source),ensure_ascii=False,indent=2))

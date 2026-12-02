"""Group directed entity-pair evidence across documents, preserving conditions and relation labels."""
import argparse
import json
from collections import defaultdict
from pathlib import Path


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("edges",type=Path)
    a=p.parse_args()
    rows=json.loads(a.edges.read_text(encoding="utf-8-sig"))
    groups=defaultdict(list)
    for row in rows:
        groups[row["from"],row["to"]].append(row)
    for (subject,obj),observations in groups.items():
        sources={r["source_id"] for r in observations}
        if len(sources)<2: continue
        print(json.dumps({"from":subject,"to":obj,"papers":sorted(sources),
                          "predicates":sorted({r["relation"] for r in observations}),
                          "observations":observations},ensure_ascii=False))

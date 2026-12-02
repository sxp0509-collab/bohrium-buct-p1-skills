"""Audit graph endpoints, duplicate identities and unresolved aliases without merging any nodes."""
import argparse
import json
import unicodedata
from collections import defaultdict,Counter
from pathlib import Path


def audit(nodes,edges):
    ids=Counter(n["id"] for n in nodes)
    forms=defaultdict(set)
    for n in nodes:
        aliases=n.get("aliases") or []
        if isinstance(aliases,str): aliases=[aliases]
        for term in [n.get("name",""),*aliases]:
            key=" ".join(unicodedata.normalize("NFKC",term).casefold().split())
            if key: forms[key].add(n["id"])
    used=set()
    issues=[]
    for i,e in enumerate(edges,1):
        ends=[e.get("from"),e.get("to")]
        used.update(ends)
        missing=[v for v in ends if v not in ids]
        fields=[k for k in ("relation","source_id","paragraph_id","quote") if not str(e.get(k) or "").strip()]
        if missing or fields: issues.append({"edge_row":i,"unknown_endpoints":missing,"missing_fields":fields})
    return {"duplicate_ids":[k for k,v in ids.items() if v>1],"edge_issues":issues,
            "alias_review":{k:sorted(v) for k,v in forms.items() if len(v)>1},"isolated":sorted(ids.keys()-used)}


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("nodes",type=Path)
    p.add_argument("edges",type=Path)
    a=p.parse_args()
    read=lambda f:json.loads(f.read_text(encoding="utf-8-sig"))
    print(json.dumps(audit(read(a.nodes),read(a.edges)),ensure_ascii=False))

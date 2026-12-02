"""Check approved terminology in aligned bilingual segments. Report candidate exceptions."""
import argparse
import json
import re
from pathlib import Path


def present(term,text):
    escaped=re.escape(term)
    left=r"(?<![A-Za-z0-9_])" if re.match("[a-zA-Z0-9]",term[0]) else ""
    right=r"(?![A-Za-z0-9_])" if re.match("[a-zA-Z0-9]",term[-1]) else ""
    return re.search(left+escaped+right,text,re.I) is not None


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("segments",type=Path,help="JSONL with id, source and translation")
    p.add_argument("glossary",type=Path,help="JSON object mapping source term to approved translation(s)")
    a=p.parse_args()
    terms=json.loads(a.glossary.read_text(encoding="utf-8-sig"))
    for s in a.segments.read_text(encoding="utf-8-sig").splitlines():
        if s.strip():
            row=json.loads(s)
            for term,variants in terms.items():
                variants=[variants] if isinstance(variants,str) else variants
                if term and present(term,row["source"]) and not any(v and present(v,row["translation"]) for v in variants):
                    print(json.dumps({"id":row["id"],"term":term,"approved":variants,"context":row["translation"]},ensure_ascii=False))

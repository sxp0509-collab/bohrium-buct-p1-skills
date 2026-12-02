"""Rank source paragraphs for a note question; return document-local identifiers and exact text."""
import argparse
import json
import math
import re
from collections import Counter
from pathlib import Path
from xml.etree import ElementTree as ET
from sections import walk
from source import records


def words(s):
    parts=re.findall(r"[a-z0-9]+|[\u3400-\u9fff]+",s.casefold())
    return [v for term in parts for v in ([term] if not re.match(r"[\u3400-\u9fff]",term) or len(term)<2 else [term[i:i+2] for i in range(len(term)-1)])]


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("query")
    p.add_argument("files",nargs="+",type=Path)
    p.add_argument("--top",type=int,default=5)
    a=p.parse_args()
    rows=[]
    for f in a.files:
        raw=walk(ET.parse(f).getroot()) if f.suffix.lower() in (".xml",".nxml") else ({"locator":k,"text":s} for k,s in records(f))
        rows.extend({"file":str(f),**r} for r in raw if r["text"].strip())
    counts=[Counter(words(r["text"])) for r in rows]
    freq=Counter(t for c in counts for t in c)
    query=set(words(a.query))
    ranked=[]
    for row,c in zip(rows,counts):
        matches=sorted(query & c.keys())
        if matches:
            score=sum(math.log1p((len(rows)+1)/(freq[t]+1))*c[t]/(c[t]+1) for t in matches)
            ranked.append((score,{**row,"matched_terms":matches}))
    for score,row in sorted(ranked,key=lambda pair:-pair[0])[:max(0,a.top)]:
        print(json.dumps(row,ensure_ascii=False))

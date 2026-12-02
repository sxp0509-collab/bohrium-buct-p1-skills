"""Index JATS figures and tables with captions, cells, footnotes and textual callouts."""
import argparse
import json
from pathlib import Path
from xml.etree import ElementTree as ET


def tag(e): return e.tag.rsplit("}",1)[-1]
def text(e): return " ".join("".join(e.itertext()).split())


def extract(root):
    refs={}
    for i,p in enumerate((x for x in root.iter() if tag(x)=="p"),1):
        for ref in p.iter():
            if tag(ref)=="xref":
                for key in ref.get("rid","").split():
                    refs.setdefault(key,[]).append({"paragraph":p.get("id") or f"p@ordinal-{i}","text":text(p)})
    for e in root.iter():
        if tag(e) not in ("fig","table-wrap"): continue
        key=e.get("id")
        rows=[]
        for tr in (node for node in e.iter() if tag(node)=="tr"):
            rows.append([{"type":tag(c),"text":text(c),"rowspan":c.get("rowspan","1"),"colspan":c.get("colspan","1")} for c in tr if tag(c) in ("th","td")])
        yield {"id":key,"type":tag(e),"captions":[text(c) for c in e if tag(c) in ("label","caption")],
               "rows":rows,"notes":[text(c) for c in e if tag(c)=="table-wrap-foot"],"mentions":refs.get(key,[])}


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("jats",type=Path)
    a=p.parse_args()
    for item in extract(ET.parse(a.jats).getroot()):
        print(json.dumps({"file":str(a.jats),**item},ensure_ascii=False))

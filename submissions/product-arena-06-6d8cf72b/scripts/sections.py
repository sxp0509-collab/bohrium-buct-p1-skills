"""Index JATS sections and original paragraph IDs, with scoped search and text excerpts."""
import argparse
import json
from pathlib import Path
from xml.etree import ElementTree as ET


def local(node):
    return node.tag.rsplit("}",1)[-1]


def walk(node, section=(),counter=None):
    if counter is None:
        counter=[0]
    tag=local(node)
    if tag in {"sec","abstract","app"}:
        title=next(("".join(n.itertext()).strip() for n in node if local(n)=="title"),"")
        section=section+(title or node.get("id") or tag,)
    if tag=="p":
        counter[0]+=1
        yield {"section":list(section),"locator":node.get("id") or f"p@ordinal-{counter[0]}",
               "locator_type":"original_id" if node.get("id") else "paragraph_ordinal",
               "text":" ".join("".join(node.itertext()).split())}
    else:
        for child in node:
            yield from walk(child,section,counter)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("file",nargs="+",type=Path)
    p.add_argument("--term",default="")
    p.add_argument("--limit",default=40,type=int,help="maximum per document; 0 for full index")
    args=p.parse_args()
    for file in args.file:
        hits=0
        for r in walk(ET.parse(file).getroot()):
            if args.term.casefold() in (" ".join(r["section"])+" "+r["text"]).casefold():
                print(json.dumps({"file":str(file),**r},ensure_ascii=False))
                hits+=1
                if args.limit and hits>=args.limit:
                    break

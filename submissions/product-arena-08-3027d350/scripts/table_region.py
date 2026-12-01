"""Assign words in a confirmed PDF table region to row bands and explicit column boundaries."""
import argparse
import bisect
import json
from pathlib import Path
from statistics import median


def extract(page, rect, cuts):
    x0,y0,x1,y1=rect
    if not x0<x1 or not y0<y1 or cuts!=sorted(set(cuts)) or any(not x0<c<x1 for c in cuts):
        raise ValueError("Check rectangle and ordered column boundaries in page coordinates")
    words=[]
    for block in page["blocks"]:
        for line in block["lines"]:
            for w in line["words"]:
                l,t,r,b=w["bbox"]
                x,y=(l+r)/2,(t+b)/2
                if x0<=x<=x1 and y0<=y<=y1:
                    words.append((y,l,x,w,block["block"]))
    groups=[]
    tolerance=0.42*median(max(1,w[3]["bbox"][3]-w[3]["bbox"][1]) for w in words) if words else 0
    for w in sorted(words,key=lambda item:(item[0],item[1])):
        if not groups or abs(w[0]-median(z[0] for z in groups[-1]))>tolerance:
            groups.append([])
        groups[-1].append(w)
    for items in groups:
        cells=[[] for _ in range(len(cuts)+1)]
        ambiguous=[]
        for _,_,x,w,block_id in sorted(items,key=lambda item:item[1]):
            cells[bisect.bisect_right(cuts,x)].append(w["text"])
            if any(w["bbox"][0]<c<w["bbox"][2] for c in cuts):
                ambiguous.append({"text":w["text"],"bbox":w["bbox"],"block":block_id})
        yield {"cells":[" ".join(c) for c in cells],"y":median(w[0] for w in items),
               "blocks":sorted({w[4] for w in items}),"crosses_boundary":ambiguous}


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("blocks",type=Path)
    p.add_argument("--page",type=int,required=True)
    p.add_argument("--rect",nargs=4,type=float,required=True)
    p.add_argument("--cuts",nargs="*",type=float,default=[])
    a=p.parse_args()
    with a.blocks.open(encoding="utf-8-sig") as stream:
        page=next((v for s in stream if s.strip() and (v:=json.loads(s))["page"]==a.page),None)
    if page is None:
        p.error("page not present")
    print(json.dumps({"page":a.page,"rect":a.rect,"cuts":a.cuts,"rows":list(extract(page,a.rect,a.cuts))},ensure_ascii=False))

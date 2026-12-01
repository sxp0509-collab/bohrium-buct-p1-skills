"""Read Poppler -bbox-layout XHTML. Coordinates are PDF points from page top left."""
import argparse
import json
from pathlib import Path
from xml.etree import ElementTree as ET


def box(el):
    return [float(el.get(k)) for k in ("xMin","yMin","xMax","yMax")]


def order(blocks,width):
    mid=width/2
    def side(b):
        x,_,r,_=b["bbox"]
        if r<=mid+2: return "L"
        if x>=mid-2: return "R"
        return "span"
    def top(b):
        return b["bbox"][1],b["bbox"][0]
    def band(items):
        left=[b for b in items if side(b)=="L"]
        right=[b for b in items if side(b)=="R"]
        overlap = bool(left and right and max(min(b["bbox"][1] for b in left),min(b["bbox"][1] for b in right)) < min(max(b["bbox"][3] for b in left),max(b["bbox"][3] for b in right)))
        return sorted(left,key=top)+sorted(right,key=top) if overlap else sorted(items,key=top)
    pending=[]
    for b in sorted(blocks,key=top):
        if side(b)=="span":
            yield from band(pending)
            pending=[]
            yield b
        else:
            pending.append(b)
    yield from band(pending)


def parse(file):
    root=ET.parse(file).getroot()
    for n,page in enumerate(root.findall(".//{*}page"),1):
        blocks=[]
        for i,el in enumerate(page.findall(".//{*}block"),1):
            lines=[]
            for line in el.findall(".//{*}line"):
                words=[{"text":w.text or "", "bbox":box(w)} for w in line.findall("{*}word")]
                lines.append({"bbox":box(line),"words":words,"text":" ".join(w["text"] for w in words)})
            blocks.append({"block":i,"bbox":box(el),"lines":lines})
        yield {"page":n,"width":float(page.get("width")),"height":float(page.get("height")),
               "blocks":list(order(blocks,float(page.get("width")))), "needs_visual_or_ocr":not bool(blocks)}


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("xhtml",type=Path)
    for page in parse(p.parse_args().xhtml):
        print(json.dumps(page,ensure_ascii=False))

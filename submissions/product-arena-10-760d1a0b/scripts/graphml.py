"""Export evidence-bound directed edges; retain parallel and conflicting assertions."""
import argparse
import json
from pathlib import Path
from xml.etree import ElementTree as ET

NS="http://graphml.graphdrawing.org/xmlns"


def export(edges):
    tag=lambda s:f"{{{NS}}}{s}"
    ET.register_namespace("",NS)
    doc=ET.Element(tag("graphml"))
    attrs=("relation","source_id","paragraph_id","quote","condition","evidence_role")
    for a in attrs:
        ET.SubElement(doc,tag("key"),{"id":a,"for":"edge","attr.name":a,"attr.type":"string"})
    graph=ET.SubElement(doc,tag("graph"),{"id":"research","edgedefault":"directed"})
    ids={}
    for e in edges:
        for k in ("from","to","relation","source_id","paragraph_id","quote"):
            if not isinstance(e.get(k),str) or not e[k].strip():
                raise ValueError(f"Edge missing a text value for {k}")
        for name in (e["from"],e["to"]):
            if name not in ids:
                # encode arbitrary names without whitespace or XML ID collisions
                nid="n"+name.encode("utf-8").hex()
                ids[name]=nid
                n=ET.SubElement(graph,tag("node"),{"id":nid})
                ET.SubElement(n,tag("desc")).text=name
        edge=ET.SubElement(graph,tag("edge"),{"source":ids[e["from"]],"target":ids[e["to"]]})
        for a in attrs:
            if e.get(a) is not None:
                ET.SubElement(edge,tag("data"),{"key":a}).text=str(e[a])
    return ET.tostring(doc,encoding="unicode")


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("edges",type=Path)
    rows=json.loads(p.parse_args().edges.read_text(encoding="utf-8-sig"))
    print(export(rows))

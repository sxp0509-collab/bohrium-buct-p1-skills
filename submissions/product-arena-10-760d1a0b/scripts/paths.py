"""Return evidence for direct and two-hop directed paths in the submitted paper graph."""
import argparse
import json
from collections import defaultdict
from pathlib import Path


def paths(edges,start,end,source=None):
    outgoing=defaultdict(list)
    for edge in edges:
        if source is None or source==edge["source_id"]:
            outgoing[edge["from"]].append(edge)
    for first in outgoing[start]:
        middle=first["to"]
        if middle==end:
            yield [first]
        elif middle!=start:
            for second in outgoing[middle]:
                if second["to"]==end:
                    yield [first,second]


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("edges",type=Path)
    p.add_argument("start")
    p.add_argument("end")
    p.add_argument("--source",help="restrict both edges to one paper")
    a=p.parse_args()
    edges=json.loads(a.edges.read_text(encoding="utf-8-sig"))
    print(json.dumps(list(paths(edges,a.start,a.end,a.source)),ensure_ascii=False,indent=2))

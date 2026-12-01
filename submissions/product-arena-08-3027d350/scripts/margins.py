"""Find recurrent running text in the top/bottom margin of Poppler page records."""
import argparse
import json
import re
from collections import defaultdict
from pathlib import Path


def candidates(pages):
    found=defaultdict(list)
    for page in pages:
        height=page["height"]
        for block in page["blocks"]:
            for line in block["lines"]:
                _,top,_,bottom=line["bbox"]
                zone="header" if bottom<=0.10*height else "footer" if top>=0.90*height else None
                if zone:
                    text=" ".join(line["text"].split())
                    if not text:
                        continue
                    # Normalize standalone pagination only, retain digits in scientific text.
                    key=re.sub(r"^(?:page\s+)?\d+(?:\s*/\s*\d+)?$","<page>",text,flags=re.I)
                    found[zone,key].append({"page":page["page"],"block":block["block"],"bbox":line["bbox"],"text":text})
    return [{"zone":z,"key":k,"locations":locs} for (z,k),locs in found.items() if len({x["page"] for x in locs})>=2]


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("pages",type=Path)
    with p.parse_args().pages.open(encoding="utf-8-sig") as stream:
        print(json.dumps(candidates(json.loads(s) for s in stream if s.strip()),ensure_ascii=False))

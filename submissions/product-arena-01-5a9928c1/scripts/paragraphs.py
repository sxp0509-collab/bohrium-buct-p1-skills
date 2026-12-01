"""Report quantity/unit changes and qualifier changes at aligned paragraph boundaries."""
import argparse
import json
import re
from pathlib import Path
from collections import Counter
from difflib import SequenceMatcher

from pair import compare

QUANTITY = re.compile(r"(?<![A-Za-z0-9.])([±+−-]?(?:\d+(?:\.\d+)?|\.\d+)(?:[Ee][+-]?\d+)?)\s*(°C|°F|μmol|µmol|mmol|mol|μm|µm|nm|mm|cm|km|mg|kg|mL|ml|μL|µL|kHz|MHz|Hz|kPa|MPa|Pa|ms|min|mM|K|g|s|h|m|%|‰)(?![A-Za-z])")


def quantities(text):
    return Counter((n.replace("−","-"),u.replace("µ","μ")) for n,u in QUANTITY.findall(text))


def paragraphs(path):
    return [v.strip() for v in re.split(r"\n\s*\n",path.read_text(encoding="utf-8-sig").strip()) if v.strip()]


def inspect(a,b):
    result=compare(a,b)
    x,y=quantities(a),quantities(b)
    result["quantities_removed"] = list((x-y).elements())
    result["quantities_added"] = list((y-x).elements())
    result["source_opening"] = a[:70]
    result["target_opening"] = b[:70]
    return result


def changes(a,b):
    matcher=SequenceMatcher(None,a.split(),b.split(),autojunk=False)
    return [{"before":" ".join(a.split()[i:j]),"after":" ".join(b.split()[k:l])}
            for tag,i,j,k,l in matcher.get_opcodes() if tag!="equal"]


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("before",type=Path)
    p.add_argument("after",type=Path)
    p.add_argument("--edits",action="store_true",help="include word-level change candidates for same-language editing")
    a=p.parse_args()
    src,dst=paragraphs(a.before),paragraphs(a.after)
    if len(src)!=len(dst):
        print(json.dumps({"review":"align split or merged paragraphs manually","paragraph_counts":[len(src),len(dst)],"whole_document":inspect("\n".join(src),"\n".join(dst))},ensure_ascii=False))
    else:
        for i,(left,right) in enumerate(zip(src,dst),1):
            report=inspect(left,right)
            if a.edits:
                report["edits"]=changes(left,right)
            print(json.dumps({"paragraph":i,**report},ensure_ascii=False))

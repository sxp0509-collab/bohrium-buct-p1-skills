"""Write TriG only for claims whose quotation can be located in their specified document."""
import argparse
import json
import sys
from pathlib import Path
from evidence import review
from nanopub import PREFIX,render


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("root",type=Path)
    p.add_argument("claims",type=Path,help="JSONL with file, source, locator, quote, statement and optional metadata")
    p.add_argument("output",type=Path)
    a=p.parse_args()
    rows=[json.loads(s) for s in a.claims.read_text(encoding="utf-8-sig").splitlines() if s.strip()]
    accepted=[]
    diagnostics=[]
    for row,check in zip(rows,review(a.root,rows)):
        if check["status"]=="verified":
            try:
                accepted.append(render(row))
                check["exported"]=True
            except (ValueError,KeyError,TypeError) as e:
                check.update(exported=False,detail=str(e))
        else: check["exported"]=False
        diagnostics.append(check)
    a.output.write_text(PREFIX+"\n"+"\n".join(accepted)+"\n",encoding="utf-8")
    print(json.dumps({"accepted":len(accepted),"total":len(rows),"rows":diagnostics},ensure_ascii=False))

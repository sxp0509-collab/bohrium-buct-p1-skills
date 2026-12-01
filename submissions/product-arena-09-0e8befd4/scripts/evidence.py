"""Batch check actual evidence rows against specific local documents and locators."""
import argparse
import zipfile
from xml.etree.ElementTree import ParseError
import json
from pathlib import Path
from source import records
from collections import defaultdict


def review(root, rows):
    cache={}
    for index,row in enumerate(rows,1):
        report={"row":index}
        try:
            f=(root/row["file"]).resolve()
            f.relative_to(root.resolve())
            if f not in cache:
                by_loc=defaultdict(list)
                for loc,text in records(f):
                    by_loc[str(loc)].append(" ".join(text.split()))
                cache[f]=by_loc
            loc=str(row["locator"])
            quote=" ".join(row["quote"].split())
            hits=cache[f].get(loc,[])
            aligned=sum(1 for s in hits if quote and quote in s)
            report.update(file=row["file"],locator=loc,matched=aligned,
                          status="verified" if aligned==1 else "ambiguous" if aligned else "review")
        except (ValueError,KeyError,OSError,TypeError,ParseError,zipfile.BadZipFile) as err:
            report.update(status="review",detail=str(err))
        yield report


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("root",type=Path)
    p.add_argument("evidence",type=Path)
    a=p.parse_args()
    with a.evidence.open(encoding="utf-8-sig") as stream:
        for row in review(a.root,(json.loads(s) for s in stream if s.strip())):
            print(json.dumps(row,ensure_ascii=False))

"""Build a source paragraph register and check coverage against translated segment IDs."""
import argparse
import json
from collections import Counter
from pathlib import Path
from source import records


def source_rows(path):
    if path.suffix.lower() in {".txt",".md"}:
        lines=path.read_text(encoding="utf-8-sig").splitlines()
        start=0
        for i,line in enumerate(lines+[""]):
            if line.strip():
                continue
            if start<i:
                yield f"L{start+1}-L{i}","\n".join(lines[start:i])
            start=i+1
    else:
        yield from records(path)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source",type=Path)
    parser.add_argument("--translation",type=Path,help="JSONL rows with id and translation")
    args=parser.parse_args()
    rows=list(source_rows(args.source))
    if args.translation:
        result=[json.loads(s) for s in args.translation.read_text(encoding="utf-8-sig").splitlines() if s.strip()]
        expected=[k for k,_ in rows]
        actual=[r["id"] for r in result]
        seen=Counter(actual)
        print(json.dumps({"missing":[k for k in expected if k not in seen],
                          "extra":sorted(set(actual)-set(expected)),
                          "duplicate":[k for k,c in seen.items() if c>1],
                          "empty":[r["id"] for r in result if not str(r.get("translation") or "").strip()],
                          "order_matches":actual==expected},ensure_ascii=False))
    else:
        for k,text in rows:
            print(json.dumps({"id":k,"source":text},ensure_ascii=False))

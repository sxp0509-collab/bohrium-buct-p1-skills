"""Protect literal spans before translation; restore only after verifying the full token set."""
import argparse
import hashlib
import json
import re
from collections import Counter
from pathlib import Path

SPAN=re.compile(r"\x60{3}[\s\S]*?\x60{3}|\x60[^\x60\n]+\x60|\$\$[\s\S]+?\$\$|(?<!\\)\$[^\n$]+?\$|\\\([\s\S]*?\\\)|\\\[[\s\S]*?\\\]|\\(?:eqref|ref|cite\w*)\{[^{}]+\}|https?://[^\s<>()\]]+|\[\d+(?:\s*[-–,;]\s*\d+)*\]")


def protect(text):
    salt=hashlib.sha256(text.encode()).hexdigest()[:10]
    prefix=f"[[KEEP-{salt}-"
    while prefix in text: prefix="["+prefix
    entries={}
    def replace(m):
        tok=f"{prefix}{len(entries)+1}]]"
        entries[tok]=m[0]
        return tok
    out=SPAN.sub(replace,text)
    return out,{"prefix":prefix,"entries":entries}


def restore(text,ledger):
    token=re.compile(re.escape(ledger["prefix"])+r"\d+\]\]")
    actual=Counter(token.findall(text))
    expected=Counter(ledger["entries"].keys())
    if actual!=expected:
        raise ValueError(f"token differences: missing={list((expected-actual).elements())}, extra={list((actual-expected).elements())}")
    return token.sub(lambda m:ledger["entries"][m[0]],text)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("mode",choices=("protect","restore"))
    p.add_argument("file",type=Path)
    p.add_argument("ledger",type=Path)
    a=p.parse_args()
    raw=a.file.read_text(encoding="utf-8-sig")
    if a.mode=="protect":
        result,ledger=protect(raw)
        a.ledger.write_text(json.dumps(ledger,ensure_ascii=False),encoding="utf-8")
    else:
        try: result=restore(raw,json.loads(a.ledger.read_text(encoding="utf-8")))
        except ValueError as e: p.exit(1,str(e)+"\n")
    print(result,end="")

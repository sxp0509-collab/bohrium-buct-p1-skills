"""Compare protected expressions, numbers and citations in two UTF-8 excerpts."""
import argparse
import json
import re
import unicodedata
from collections import Counter
from pathlib import Path

MATH = re.compile(r"\$\$.*?\$\$|(?<!\\)\$(?:\\.|[^$\n])+?\$|\\\(.*?\\\)|\\\[.*?\\\]", re.S)
NUMBER = re.compile(r"(?<![A-Za-z0-9])(?:[<>≤≥≈±]\s*)?[+−-]?(?:\d+(?:[.,]\d+)*|\.\d+)(?:[eE][+-]?\d+)?(?:\s*[%‰°])?")
CITE = re.compile(r"\[(?:\s*\d+(?:\s*[,;–—-]\s*\d+)*\s*)\]|\\(?:cite\w*|ref|eqref)\{[^}]+\}")
CUE = re.compile(r"\b(?:not|no|only|unless|except|may|might|could|suggests?|significantly|associated|caused?)\b|未见|仅在|可能|相关|导致|显著", re.I)


def tokens(text):
    groups = {}
    for name, pattern in (("math", MATH), ("citation", CITE), ("numeric", NUMBER)):
        groups[name] = Counter(re.sub(r"\s+", "", v) for v in pattern.findall(text))
        text = pattern.sub(" ", text)
    return groups


def compare(a, b):
    left, right = tokens(a), tokens(b)
    diff = {k: {"source_only": list((v-right[k]).elements()), "target_only": list((right[k]-v).elements())}
            for k,v in left.items() if v != right[k]}
    return {"review_by_kind": diff, "scope_words": [CUE.findall(a), CUE.findall(b)]}


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("source", type=Path)
    p.add_argument("target", type=Path)
    a = p.parse_args()
    read = lambda f: unicodedata.normalize("NFC", f.read_text(encoding="utf-8-sig"))
    print(json.dumps(compare(read(a.source), read(a.target)), ensure_ascii=False, indent=2))

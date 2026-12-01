"""Locate a source quote in one named document and report exact record matches."""
import argparse
import json
import re
from pathlib import Path
from source import records


def locate(file, quote, locator=None):
    clean = lambda text: re.sub(r"\s+", " ", text).strip()
    needle = clean(quote)
    if not needle:
        raise ValueError("Provide a nonempty quotation")
    matches = [loc for loc,text in records(file) if (locator is None or loc == locator) and needle in clean(text)]
    return {"source":file.name, "matches":matches, "outcome":"located" if len(matches)==1 else "ambiguous" if matches else "review"}


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("file",type=Path)
    p.add_argument("quote")
    p.add_argument("--locator")
    a = p.parse_args()
    print(json.dumps(locate(a.file,a.quote,a.locator),ensure_ascii=False))

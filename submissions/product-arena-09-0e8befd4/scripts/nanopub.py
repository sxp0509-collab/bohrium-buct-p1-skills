"""Serialize verified atomic claims as TriG. Each JSONL input row is described in SKILL.md."""
import argparse
import hashlib
import json
from pathlib import Path

PREFIX = """@prefix np: <http://www.nanopub.org/nschema#> .
@prefix prov: <http://www.w3.org/ns/prov#> .
@prefix dct: <http://purl.org/dc/terms/> .
@prefix rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> ."""


def literal(text):
    return json.dumps(text,ensure_ascii=False)


def render(row):
    fields = [row[k] for k in ("source","locator","quote","statement")]
    if not all(isinstance(v,str) and v.strip() for v in fields):
        raise ValueError("Empty evidence or statement")
    source,loc,quote,statement = map(literal,fields)
    # Source-paper metadata is separate from the creator of the nanopublication.
    metadata={k:row[k] for k in ("authors","year","doi","version") if row.get(k)}
    if "authors" in metadata and (not isinstance(metadata["authors"],list) or not all(isinstance(s,str) and s.strip() for s in metadata["authors"])):
        raise ValueError("authors must be a list of names")
    digest=hashlib.sha256(json.dumps([fields,metadata] if metadata else fields,sort_keys=True,ensure_ascii=False).encode()).hexdigest()
    base="urn:sha256:"+digest
    node=lambda name:"<"+base+name+">"
    n,a,p,i,e=[node(s) for s in ("","#assertion","#provenance","#pubinfo","#evidence")]
    paper=node("#source")
    provenance=[f"{a} prov:wasDerivedFrom {e} .",f"{e} rdf:value {quote} ; dct:source {source} ; dct:identifier {loc} ; prov:wasDerivedFrom {paper} .", f"{paper} dct:identifier {source} ."]
    for author in metadata.get("authors",[]):
        provenance.append(f"{paper} dct:creator {literal(author)} .")
    for key,predicate in (("year","dct:date"),("doi","dct:identifier"),("version","dct:hasVersion")):
        if key in metadata:
            provenance.append(f"{paper} {predicate} {literal(str(metadata[key]))} .")
    return "\n".join((f"{node('#head')} {{ {n} a np:Nanopublication ; np:hasAssertion {a} ; np:hasProvenance {p} ; np:hasPublicationInfo {i} . }}",
                      f"{a} {{ {node('#claim')} rdf:value {statement} . }}",
                      f"{p} {{ {' '.join(provenance)} }}",
                      f"{i} {{ {n} dct:identifier {literal(base)} . }}"))


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("claims",type=Path)
    rows=[json.loads(s) for s in p.parse_args().claims.read_text(encoding="utf-8-sig").splitlines() if s.strip()]
    print(PREFIX)
    for row in rows:
        print(render(row))


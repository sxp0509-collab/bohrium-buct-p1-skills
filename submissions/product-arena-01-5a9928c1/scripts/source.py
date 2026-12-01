"""Search actual source strings in JSON, JATS, DOCX and UTF-8 text; verify result identity."""
import argparse
import json
import re
import sys
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET


def leaves(value, path=""):
    if isinstance(value, dict):
        for key, item in value.items():
            key = key.replace("~", "~0").replace("/", "~1")
            yield from leaves(item, path + "/" + key)
    elif isinstance(value, list):
        for i, item in enumerate(value):
            yield from leaves(item, path + "/" + str(i))
    elif isinstance(value, (str, float, int)) and not isinstance(value, bool):
        yield path or "/", str(value)


def records(file):
    ext = file.suffix.lower()
    if ext == ".json":
        yield from leaves(json.loads(file.read_text(encoding="utf-8-sig")))
    elif ext in {".xml", ".nxml", ".docx"}:
        if ext == ".docx":
            with zipfile.ZipFile(file) as z:
                root = ET.fromstring(z.read("word/document.xml"))
        else:
            root = ET.parse(file).getroot()
        for i, e in enumerate(root.iter()):
            tag = e.tag.rsplit("}", 1)[-1]
            if tag in {"p", "title", "article-title", "td", "th", "label", "ref"}:
                if ext == ".docx":
                    value = "".join(t.text or "" for t in e.iter() if t.tag.endswith("}t"))
                else:
                    value = "".join(e.itertext())
                yield e.get("id") or f"{tag}@xml-element-{i}", value
    elif ext in {".md", ".txt", ".tex", ".bib", ".ris", ".csv", ".tsv", ".yaml", ".yml", ".toml", ".ini", ".py", ".sh", ".log", ".jsonl"}:
        for i, line in enumerate(file.read_text(encoding="utf-8-sig").splitlines(), 1):
            if line.strip():
                yield f"L{i}", line


def find(root, term, limit):
    count = 0
    for file in sorted(root.rglob("*")):
        if not file.is_file() or file.name in {"case.json", "task.md"}:
            continue
        try:
            for loc, value in records(file):
                pos = value.casefold().find(term.casefold())
                if pos >= 0:
                    print(json.dumps({"file": file.relative_to(root).as_posix(), "locator": loc,
                                      "excerpt": value[max(0, pos-80):pos+max(240,len(term))]}, ensure_ascii=False))
                    count += 1
                    if limit and count >= limit:
                        return
        except (OSError, UnicodeError, ValueError, ET.ParseError, zipfile.BadZipFile, KeyError) as err:
            print(f"{file.name}: {err}", file=sys.stderr)


def check_schema(spec, data, at, errors):
    if not isinstance(spec, dict):
        return
    kinds = {"object":dict, "array":list, "string":str, "boolean":bool, "integer":int, "null":type(None)}
    def fits(kind):
        if kind == "number":
            return type(data) in (float, int)
        return kind not in kinds or type(data) is kinds[kind]
    types = spec.get("type", [])
    if isinstance(types, str):
        types = [types]
    if isinstance(types, list) and types and not any(fits(t) for t in types if isinstance(t,str)):
        errors.append(f"{at}: expected {types}")
        return
    if isinstance(spec.get("enum"), list) and data not in spec["enum"]:
        errors.append(f"{at}: outside enum")
    if isinstance(data, dict):
        fields = spec.get("required", [])
        if isinstance(fields,list):
            errors.extend(f"{at}: missing {key}" for key in fields if isinstance(key,str) and key not in data)
        props = spec.get("properties", {})
        if isinstance(props, dict):
            for key in props.keys() & data.keys():
                check_schema(props[key], data[key], at+"/"+key, errors)
    if isinstance(data,list):
        for i,value in enumerate(data):
            check_schema(spec.get("items"),value,f"{at}/{i}",errors)


def verify(case, result):
    errors = []
    if not isinstance(result,dict):
        print("result.json must be an object")
        return 1
    if "case_id" not in case or "case_id" not in result or type(case["case_id"]) is not type(result["case_id"]) or case["case_id"] != result["case_id"]:
        errors.append("Missing or changed case_id")
    contract = case.get("output_contract", {})
    spec = contract
    if isinstance(contract,dict):
        for wrapper in ("result_json","schema"):
            if isinstance(contract.get(wrapper),(list,dict)):
                spec = contract[wrapper]
                break
    if isinstance(spec,dict):
        check_schema(spec,result,"$",errors)
        fields = next((spec[key] for key in ("required_fields","result_json_fields","fields") if isinstance(spec.get(key),list)),None)
        if fields is None and not any(key in spec for key in ("type","properties","required","$schema","description","additionalProperties","artifacts","files")):
            fields = list(spec)
    else:
        fields = spec
    if isinstance(fields,list):
        for field in fields:
            key = field.get("name") if isinstance(field,dict) and field.get("required",True) else field
            if isinstance(key,str) and key not in result:
                errors.append("Check contract key: "+key)
    print(json.dumps({"review":errors, "contract":contract},ensure_ascii=False))
    return int(bool(errors))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="cmd", required=True)
    f = sub.add_parser("find")
    f.add_argument("root", type=Path)
    f.add_argument("term", nargs="?", default="")
    f.add_argument("--limit", type=int, default=30)
    v = sub.add_parser("verify")
    v.add_argument("case", type=Path)
    v.add_argument("result", type=Path)
    a = p.parse_args()
    if a.cmd == "find":
        find(a.root, a.term, a.limit)
    else:
        read = lambda path: json.loads(path.read_text(encoding="utf-8-sig"))
        sys.exit(verify(read(a.case), read(a.result)))

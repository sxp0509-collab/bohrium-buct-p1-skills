"""Read a rendered page using Tesseract TSV and map recognised words back to PDF page points."""
import argparse
import csv
import io
import json
import struct
import subprocess
from pathlib import Path


def png_size(file):
    with file.open("rb") as f: header=f.read(24)
    if header[:8]!=b"\x89PNG\r\n\x1a\n" or header[12:16]!=b"IHDR":
        raise ValueError("Expected full-page PNG")
    return struct.unpack(">II",header[16:24])


def mapped(tsv,width,height,page_w,page_h):
    for row in csv.DictReader(io.StringIO(tsv),delimiter="\t"):
        if row["level"]!="5" or not (row["text"] or "").strip(): continue
        x,y,w,h=[int(row[k]) for k in ("left","top","width","height")]
        conf=float(row["conf"])
        yield {"text":row["text"],"line":[row[k] for k in ("block_num","par_num","line_num")],
               "bbox":[x*page_w/width,y*page_h/height,(x+w)*page_w/width,(y+h)*page_h/height],
               "ocr_confidence":conf,"review":conf<70}


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("image",type=Path)
    p.add_argument("--page",type=int,required=True)
    p.add_argument("--size",nargs=2,type=float,required=True,help="displayed PDF page width and height in points")
    p.add_argument("--lang",default="eng")
    p.add_argument("--tsv",type=Path,help="reuse original Tesseract TSV for this full page")
    a=p.parse_args()
    w,h=png_size(a.image)
    if min(*a.size,w,h)<=0 or a.page<1: p.error("invalid page or dimensions")
    if a.tsv:
        data=a.tsv.read_text(encoding="utf-8-sig")
    else:
        run=subprocess.run(["tesseract",a.image,"stdout","-l",a.lang,"tsv"],capture_output=True,timeout=100)
        if run.returncode: p.exit(1,run.stderr.decode(errors="replace")[-1200:])
        data=run.stdout.decode("utf-8")
    print(json.dumps({"page":a.page,"method":"ocr","words":list(mapped(data,w,h,*a.size))},ensure_ascii=False))

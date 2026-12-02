"""Extract actual PDF blocks, flag suspect text layers, and render selected pages for inspection."""
import argparse
import json
import shutil
import subprocess
import tempfile
from pathlib import Path
from blocks import parse


def execute(args):
    if not shutil.which(args[0]):
        raise SystemExit("Missing utility: "+args[0])
    r=subprocess.run(args,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=120)
    if r.returncode:
        raise SystemExit(r.stderr.decode(errors="replace")[-1500:] or str(r.returncode))


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("pdf",type=Path)
    p.add_argument("--preview",type=Path,help="directory for requested and low-text page PNGs")
    p.add_argument("--page",type=int,action="append",default=[],help="also render this physical page")
    a=p.parse_args()
    if a.preview: a.preview.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        x=Path(tmp)/"layout.xhtml"
        execute(["pdftotext","-bbox-layout",str(a.pdf),str(x)])
        for page in parse(x):
            words=[w["text"] for b in page["blocks"] for l in b["lines"] for w in l["words"]]
            text="".join(words)
            reasons=[]
            if not text.strip(): reasons.append("empty_text_layer")
            elif len(text)<30: reasons.append("sparse_text")
            if "\ufffd" in text: reasons.append("replacement_character")
            page["text_layer_review"]=reasons
            n=page["page"]
            if a.preview and (reasons or n in a.page):
                out=a.preview/f"page-{n}"
                execute(["pdftoppm","-f",str(n),"-l",str(n),"-r","135","-png","-singlefile",str(a.pdf),str(out)])
                page["preview"]=str(out.with_suffix(".png"))
            print(json.dumps(page,ensure_ascii=False))

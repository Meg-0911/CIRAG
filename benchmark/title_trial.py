"""Thử ưu tiên tiêu đề trên đúng mẫu validation 200, sử dụng lại prompt không đổi."""
import argparse
import json
from pathlib import Path
from types import SimpleNamespace
from zipfile import ZipFile

if __package__:
    from . import full,score
else:
    import full,score

ROOT=full.ROOT
RUN=ROOT/"results/validation200"
SLUG="LM06 Title Validation Dec17"


def read(path):
    return json.loads(path.read_bytes())


def source():
    qs=read(ROOT/"confirm/validation200_questions.json")
    ids=[q["id"] for q in qs]
    with ZipFile(RUN/"TV2_validation200.zip") as z:
        base=score.index(json.loads(z.read("rows.json")),ids)
    order={q["id"]:full.title_order(q["question"],base[q["id"]]["trace"]["ranking"]) for q in qs}
    changed=[q for q in qs if order[q["id"]][:4]!=base[q["id"]]["baseline"]["retrieved_titles"]]
    if len(qs)!=200 or len(changed)!=88:
        raise ValueError("Sai mẫu validation")
    return qs,base,order,changed


def build(folder,owner):
    changed=source()[-1]
    options=SimpleNamespace(folder=folder,owner=owner,split="title200",
                            first=1,v3=True,title_first=True,title_yesno=False)
    full.make_notebook(options,changed,SLUG)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder",type=Path)
    parser.add_argument("owner")
    args=parser.parse_args()
    build(args.folder,args.owner)

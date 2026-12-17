"""Tạo notebook V3 và ghép kết quả câu nguồn với V1 và đối chứng đã lưu."""
import argparse
import base64
import gzip
import json
import math
from pathlib import Path
from statistics import mean
from zipfile import ZipFile

if __package__:
    from . import score
    from .baseline.shared import baseline_prompt
else:
    import score
    from baseline.shared import baseline_prompt

ROOT = Path(__file__).resolve().parent
RUN = ROOT / "results/validation200"
SOURCE = ROOT / "confirm"
SLUG = "lm06-vimqa-sentence-dec17"


def source_passages(q, steps):
    selected = {(f["title"], f["sent_id"]) for s in steps for f in s["selected"]}
    docs = {p["title"]: p["sentences"] for p in q["passages"]}
    passages = []
    for step in steps:
        for t in step["titles"]:
            indices = sorted(i for title,i in selected if title == t)
            if indices:
                passages.append(dict(title=t, sentences=[docs[t][i] for i in indices]))
    return passages


def inputs():
    questions = json.loads((SOURCE/"validation200_questions.json").read_bytes())
    with ZipFile(RUN/"TV3_validation200.zip") as z:
        rows = score.index(json.loads(z.read("rows.json")), [q["id"] for q in questions])
    tasks = []
    for q in questions:
        row = rows[q["id"]]
        if score.normalize(row["v1"]["prediction"]) != score.ABSTAIN:
            continue
        passages = source_passages(q, row["trace"]["steps"])
        if passages:
            tasks.append(dict(id=q["id"], question=q["question"], passages=passages))
    if len(tasks)!=97:
        raise ValueError("Sai số câu cần đọc lại")
    return tasks,rows


def notebook(folder, owner, title, slug, intro, cells):
    doc = json.loads((ROOT/"LM06_VIMQA.ipynb").read_bytes())
    src = ["".join(c["source"]) for c in doc["cells"]]
    doc["cells"] = [dict(cell_type="markdown",metadata={},source=[
        f"# LM06 · {title}\n",intro+"\n",
        "Kế thừa LM06_VIMQA.ipynb của nhóm. [VIMQA](https://huggingface.co/datasets/nguyenlab/vimqa) · "
        "[Qwen](https://huggingface.co/Qwen/Qwen2.5-3B-Instruct) · "
        "[BM25](https://github.com/dorianbrown/rank_bm25) · "
        "[CIRAG §3.3–3.4](https://aclanthology.org/2026.acl-long.1203/)"])]
    setup = """import os, torch
if not torch.cuda.is_available():
    raise RuntimeError("Cần GPU miễn phí")
os.environ["HF_HUB_DISABLE_XET"]="1"
os.environ["HF_HUB_DOWNLOAD_TIMEOUT"]="120"
print(torch.cuda.get_device_name())"""
    for code in [setup,src[1].replace("Colab","Kaggle"),src[3],*cells]:
        compile(code.strip(),"notebook","exec")
        doc["cells"].append(dict(cell_type="code",metadata={},execution_count=None,
                                 outputs=[],source=code.strip().splitlines(True)))
    folder.mkdir(exist_ok=True,parents=True)
    name = slug+".ipynb"
    (folder/name).write_text(json.dumps(doc,ensure_ascii=False),encoding="utf8")
    meta = dict(id=owner+"/"+slug,title=title,code_file=name,language="python",
                kernel_type="notebook",is_private=True,enable_gpu=True,enable_internet=True,
                dataset_sources=[],competition_sources=[],kernel_sources=[])
    (folder/"kernel-metadata.json").write_text(json.dumps(meta),encoding="utf8")


def embed(tasks):
    raw = json.dumps(tasks,ensure_ascii=False,sort_keys=True)
    encoded = base64.b64encode(gzip.compress(raw.encode(),mtime=0)).decode()
    return ("import base64, gzip\npayload=(\n" +
            "\n".join(repr(encoded[i:i+120]) for i in range(0,len(encoded),120)) +
            "\n)\nraw=gzip.decompress(base64.b64decode(payload))\n"
            f'assert hashlib.sha256(raw).hexdigest()=="{score.sha(raw)}"\n'
            "tasks=json.loads(raw)")


def build(folder,owner):
    tasks,_ = inputs()
    notebook(folder,owner,"LM06 VIMQA Sentence Dec17",SLUG,
             "Chỉ sinh từ câu nguồn khi V1 từ chối. Ghép đáp án và chấm ở máy trưởng nhóm.",
             [embed(tasks),'''from importlib.metadata import version
model=QwenGenerator()
config=dict(model=model.info, gpu=torch.cuda.get_device_name(), torch=str(torch.__version__),
            versions={k:version(k) for k in packages}, sha256=hashlib.sha256(raw).hexdigest())
results=[]
for task in tasks:
    model.synchronize()
    start=time.perf_counter()
    prompt=baseline_prompt(task["question"],task["passages"])
    answer=model.generate(prompt)
    model.synchronize()
    elapsed=time.perf_counter()-start
    if not answer.strip():
        raise ValueError(task["id"])
    results.append(dict(id=task["id"], prediction=answer, seconds=elapsed,
                        prompt_sha256=hashlib.sha256(prompt.encode()).hexdigest()))
    Path("sentence.tmp").write_text(json.dumps(dict(config=config,rows=results),
                                   ensure_ascii=False),encoding="utf8")
    Path("sentence.tmp").replace("sentence.json")
print(len(results))'''])


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder",type=Path)
    parser.add_argument("owner")
    args=parser.parse_args()
    build(args.folder,args.owner)

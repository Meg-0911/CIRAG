"""Đóng gói notebook riêng tư cho Kaggle từ mã V1 và dữ liệu không có nhãn."""
import base64
import gzip
import json
from pathlib import Path
import sys
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parent
SLUG = "lm06-vimqa-ablation-dec15"


def build(folder, owner):
    nb = json.loads((ROOT / "LM06_VIMQA.ipynb").read_bytes())
    src = ["".join(cell["source"]) for cell in nb["cells"]]
    questions = json.loads((ROOT / "validation_questions.json").read_bytes())
    with ZipFile(ROOT / "results/irag_validation.zip") as z:
        preds, traces, cfg = [json.loads(z.read("irag_"+k+".json"))
                              for k in ("predictions", "traces", "config")]
    assert all([p["id"] for p in rows] == [q["id"] for q in questions] for rows in (preds,traces))
    payload = json.dumps([questions, preds, [t["steps"] for t in traces], cfg],
                         ensure_ascii=False).encode()
    encoded = base64.b64encode(gzip.compress(payload, mtime=0)).decode()
    nb["cells"] = []

    def add(code, md=False):
        cell = dict(cell_type="markdown" if md else "code", metadata={},
                    source=code.strip().splitlines(True))
        if not md:
            compile(code.strip(), "cell", "exec")
            cell.update(outputs=[], execution_count=None)
        nb["cells"].append(cell)

    add("""# LM06 · Hai thử nghiệm trên VIMQA
A đọc lại đoạn khi V1 từ chối. B tiếp tục lượt hai khi V1 đã dừng.
Kế thừa mã TV2 và TV3 trong LM06_VIMQA.ipynb. Chấm riêng sau khi tải kết quả.
[VIMQA](https://huggingface.co/datasets/nguyenlab/vimqa) · [Qwen](https://huggingface.co/Qwen/Qwen2.5-3B-Instruct) · [BM25](https://github.com/dorianbrown/rank_bm25) · [CIRAG](https://aclanthology.org/2026.acl-long.1203/)""", True)
    add("""import os, torch
assert torch.cuda.is_available(), "Cần GPU miễn phí"
os.environ["HF_HUB_DISABLE_XET"]="1"
os.environ["HF_HUB_DOWNLOAD_TIMEOUT"]="120"
print(torch.cuda.get_device_name())""")
    add(src[1].replace("Colab", "Kaggle"))
    add(src[3])
    add(src[5])
    add("import base64,gzip\npayload = (\n" +
        "\n".join(repr(encoded[i:i+120]) for i in range(0,len(encoded),120)) +
        "\n)\nquestions, old, histories, cfg = json.loads(gzip.decompress(base64.b64decode(payload)))")
    add(src[8].split("def read_benchmark")[0]+"""
assert hashlib.sha256(json.dumps(questions,ensure_ascii=False,sort_keys=True).encode()).hexdigest()==QUESTION_HASH
assert cfg["model"]["revision"]==MODEL_REVISION and cfg["model"]["system_prompt"]==SYSTEM_PROMPT
assert (EXTRACT, PLAN)==(cfg["extract"], cfg["plan"])
assert len(questions)==len(old)==len(histories)==100
model=QwenGenerator()
print(model.info)
""")
    continuation = src[6].replace("def infer(q, model):", "def continue_v1(q, model, first):").replace(
        "titles, history, steps = [], [], []",
        'titles, history, steps = list(first["titles"]), list(first["selected"]), [first]').replace(
        "range(2)", "range(1, 2)")
    assert "range(1, 2)" in continuation and 'list(first["selected"])' in continuation
    add(continuation)
    add('''
def fallback(q, p):
    titles = p["retrieved_titles"]
    docs = {d["title"]:d for d in q["passages"]}
    model.synchronize()
    start = time.perf_counter()
    prompt = baseline_prompt(q["question"], [docs[t] for t in titles])
    answer = model.generate(prompt)
    model.synchronize()
    elapsed = time.perf_counter()-start
    return dict(id=q["id"], prediction=answer, retrieved_titles=titles,
                elapsed_seconds=elapsed), dict(id=q["id"], prompt=prompt, prediction=answer)

def run_variant(method):
    results, traces = [], []
    path = Path(method+".json")
    meta = dict(method=method, questions_sha256=QUESTION_HASH, model=model.info,
                gpu=torch.cuda.get_device_name(), torch=str(torch.__version__),
                backend={k:version(k) for k in packages}, extract=EXTRACT, plan=PLAN)
    for q,p,steps in zip(questions,old,histories):
        assert q["id"]==p["id"]
        if method=="A":
            if tokenize(p["prediction"]) != tokenize("không đủ thông tin"):
                continue
            row, trace = fallback(q,p)
        else:
            if len(steps)!=1:
                continue
            row, trace = continue_v1(q,model,steps[0])
        assert row["prediction"].strip()
        results.append(row)
        traces.append(trace)
        tmp = path.with_suffix(".tmp")
        tmp.write_text(json.dumps(dict(config=meta, predictions=results, traces=traces),
                                  ensure_ascii=False), encoding="utf8")
        tmp.replace(path)
        if len(results)%10==0:
            print(method,len(results),flush=True)
    assert len(results)=={"A":59,"B":85}[method]
    print(method, len(results), "hoàn tất")
''')
    add('run_variant("A")')
    add('run_variant("B")')
    folder.mkdir(exist_ok=True, parents=True)
    filename = "LM06_AB.ipynb"
    (folder/filename).write_text(json.dumps(nb,ensure_ascii=False), encoding="utf8")
    metadata = dict(id=owner+"/"+SLUG, title="LM06 VIMQA Ablation Dec15",
                    code_file=filename, language="python",kernel_type="notebook",
                    is_private=True, enable_gpu=True, enable_internet=True,
                    dataset_sources=[],competition_sources=[],kernel_sources=[])
    (folder/"kernel-metadata.json").write_text(json.dumps(metadata), encoding="utf8")


if __name__ == "__main__":
    build(Path(sys.argv[1]), sys.argv[2])

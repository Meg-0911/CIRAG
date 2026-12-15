"""Ghép đầu ra Kaggle theo ID, chấm trên máy sau khi suy luận."""
import json
import math
from pathlib import Path
from statistics import mean
from zipfile import ZipFile
if __package__:
    from . import score
else:
    import score

ROOT = Path(__file__).resolve().parent
RESULTS = ROOT / "results"


def read(path):
    return json.loads(path.read_bytes())


def compare(folder):
    v1 = RESULTS / "irag_validation.zip"
    previous = score.compare(RESULTS / "baseline_validation.zip", v1)
    assert previous == read(RESULTS / "qa_scores.json")
    with ZipFile(v1) as z:
        cfg, preds, traces = [json.loads(z.read("irag_"+key+".json"))
                              for key in ("config", "predictions", "traces")]
    original = {p["id"]: p for p in preds}
    histories = score.index(traces, original)
    refs = score.index(read(ROOT / "validation_references.json"), original)
    ranks = score.index(read(ROOT / "bm25.json")["cases"], original)
    cases = score.index(previous["cases"], original)
    groups = {"all":list(original), "binary":[], "other":[]}
    for i in original:
        groups["binary" if score.normalize(refs[i]["answer"]) in score.BINARY else "other"].append(i)
    summary = {name:{"n":len(ids)} for name,ids in groups.items()}
    for method in ("A", "B"):
        if folder.is_dir():
            data = read(folder / (method+".json"))
        else:
            with ZipFile(folder) as z:
                data = json.loads(z.read(method+".json"))
        meta = data["config"]
        assert meta["method"] == method
        for key in ("questions_sha256", "extract", "plan"):
            assert meta[key] == cfg[key]
        for key in ("model","revision","system_prompt","max_new_tokens","do_sample","num_beams","dtype"):
            assert meta["model"][key] == cfg["model"][key]
        ids_changed = [i for i in original if (cases[i]["irag"]["abstain"] if method=="A"
                                                else len(histories[i]["steps"])==1)]
        assert len(ids_changed)==(59 if method=="A" else 85)
        changes = score.index(data["predictions"],ids_changed)
        details = score.index(data["traces"],ids_changed)
        for i,p in changes.items():
            t = details[i]
            assert p["prediction"].strip() and p["prediction"]==t["prediction"]
            assert math.isfinite(p["elapsed_seconds"]) and p["elapsed_seconds"]>0
            if method=="A":
                assert p["retrieved_titles"]==original[i]["retrieved_titles"]
            else:
                assert t["steps"][0]==histories[i]["steps"][0] and len(t["steps"])==2
                assert t["steps"][1]["query"]==histories[i]["question"]
                assert p["retrieved_titles"]==ranks[i]["top4"]==sum((s["titles"] for s in t["steps"]),[])
        rows = score.evaluate(original | changes,refs)
        for i,row in rows.items():
            elapsed = row.pop("seconds")
            row["extra_seconds"] = elapsed if i in changes else 0
            cases[i][method]=row
        for group,ids in groups.items():
            stats = {key:mean(rows[i][key] for i in ids) for key in
                     ("em","f1","both","title_recall","abstain","passages","extra_seconds")}
            stats["rerun"]=sum(i in changes for i in ids)
            stats["gained"]=sum(rows[i]["em"]>cases[i]["irag"]["em"] for i in ids)
            stats["lost"]=sum(rows[i]["em"]<cases[i]["irag"]["em"] for i in ids)
            summary[group][method]=stats
    return dict(summary=summary,cases=list(cases.values()))


if __name__=="__main__":
    import sys
    result=compare(Path(sys.argv[1]) if len(sys.argv)>1 else RESULTS/"ab_validation.zip")
    dest = RESULTS/"ab_scores.json"
    if dest.exists():
        if read(dest) != result:
            raise ValueError("Kết quả khác bản lưu. Giữ nguyên bản cũ để đối chiếu.")
    else:
        with dest.open("x",encoding="utf8") as f:
            json.dump(result,f,ensure_ascii=False,indent=2)
    print(json.dumps(result["summary"],indent=2))

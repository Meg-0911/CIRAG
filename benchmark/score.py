"""Chấm hai ZIP do LM06_VIMQA.ipynb tạo ra. Chỉ dùng thư viện chuẩn Python."""
import argparse
from collections import Counter
import hashlib
import json
import math
from pathlib import Path
from statistics import mean
import unicodedata
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
BINARY = {"đúng", "không"}
ABSTAIN = "không đủ thông tin"


def normalize(text):
    text = unicodedata.normalize("NFC", text).lower()
    return " ".join("".join(" " if unicodedata.category(c).startswith("P") else c
                            for c in text).split())


def scores(prediction, gold):
    p, g = normalize(prediction), normalize(gold)
    em = int(p == g)
    if g in BINARY or p == ABSTAIN:
        return em, float(em)
    hits = sum((Counter(p.split()) & Counter(g.split())).values())
    return em, 2 * hits / (len(p.split()) + len(g.split()))


def index(rows, ids):
    table = {row["id"]: row for row in rows}
    if len(rows) != len(table) or set(table) != set(ids):
        raise ValueError(f"Có ID trùng, thiếu hoặc ngoài mẫu {len(ids)} câu")
    return table


def sha(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def read_run(path, method, questions, bm25):
    with ZipFile(path) as z:
        cfg, preds, traces = [json.loads(z.read(f"{method}_{key}.json"))
                              for key in ("config", "predictions", "traces")]
    model = cfg["model"]
    irag = method == "irag"
    if (cfg["method"] != method or cfg["questions_sha256"] !=
            "25182dedb5ac52d199306f406f1449252f2c2298f6d2e0f5c2d7900570fb5f8b"
            or cfg["backend"]["rank-bm25"] != "0.2.2"
            or cfg["backend"]["transformers"] != "4.57.3"
            or cfg["bm25"] != dict(k1=1.5, b=0.75, epsilon=0.25)
            or cfg["max_passages"] != 4 or cfg["hops"] != (2 if irag else 1)
            or model["model"] != "Qwen/Qwen2.5-3B-Instruct"
            or model["revision"] != "aa8e72537993ba99e69dfaafa59ed015b17504d1"
            or model["do_sample"] or model["num_beams"] != 1
            or model["dtype"] != "torch.float16" or model["max_new_tokens"] != 96
            or sha(model["system_prompt"]) != "b2ee326b476ccb17d413985634cc6561ef7d67cc9034765cd131e854b6707942"):
        raise ValueError(f"Sai cấu hình {method}")
    if irag and (cfg["limits"] != [640, 192, 96] or
                 sha(cfg["extract"]) != "3c67d87bfea8665481eb49b0dbd54f781269ef44eb0b3a0c97a977bbd58d0082" or
                 sha(cfg["plan"]) != "5df9cdb529a402951319e81b3de7b2a9e1fe89609975c368a752f6462f7e6aa8"):
        raise ValueError("Sai cấu hình tích hợp V1")
    preds, traces = index(preds, questions), index(traces, questions)
    for uid, p in preds.items():
        trace = traces[uid]
        titles = p["retrieved_titles"]
        allowed = {x["title"] for x in questions[uid]["passages"]}
        k = 2 if irag else 4
        if (not p["prediction"].strip() or p["prediction"] != trace["prediction"]
                or not math.isfinite(p["elapsed_seconds"]) or p["elapsed_seconds"] <= 0
                or len(titles) not in (k, 4) or len(set(titles)) != len(titles)
                or not set(titles) <= allowed or titles[:k] != bm25[uid]["top4"][:k]):
            raise ValueError(f"{method} sai dữ liệu ở {uid}")
        if irag:
            if (any(len(step["titles"]) != 2 for step in trace["steps"])
                    or titles != [t for step in trace["steps"] for t in step["titles"]]):
                raise ValueError(f"Sai lượt truy xuất ở {uid}")
        elif trace["ranking"][:4] != titles:
            raise ValueError(f"Sai thứ hạng ở {uid}")
    return preds


def evaluate(preds, refs):
    cases = {}
    for uid, ref in refs.items():
        p = preds[uid]
        titles = p["retrieved_titles"]
        gold = {e["title"] for e in ref["evidence"]}
        em, f1 = scores(p["prediction"], ref["answer"])
        cases[uid] = dict(prediction=p["prediction"], em=em, f1=f1,
                          title_recall=len(gold.intersection(titles)) / len(gold),
                          both=int(gold.issubset(titles)), passages=len(titles),
                          abstain=int(normalize(p["prediction"]) == ABSTAIN),
                          seconds=p["elapsed_seconds"])
    return cases


def compare(baseline, irag):
    def load(name, expected):
        rows = json.loads((HERE / f"validation_{name}.json").read_text(encoding="utf-8"))
        if sha(json.dumps(rows, ensure_ascii=False, sort_keys=True)) != expected:
            raise ValueError(f"Sai tệp validation_{name}.json")
        return {row["id"]: row for row in rows}

    qs = load("questions", "25182dedb5ac52d199306f406f1449252f2c2298f6d2e0f5c2d7900570fb5f8b")
    bm25 = index(json.loads((HERE / "bm25.json").read_text(encoding="utf-8"))["cases"], qs)
    runs = {m: read_run(p, m, qs, bm25) for m, p in [("baseline", baseline), ("irag", irag)]}
    refs = load("references", "e484ca2ee0563de131795f7816f5f30d43462bfcb4e6f2d93cad4ccaf8c48a07")
    cases = {m: evaluate(preds, refs) for m, preds in runs.items()}
    groups = {"all": list(qs), "binary": [], "other": []}
    for uid in qs:
        groups["binary" if normalize(refs[uid]["answer"]) in BINARY else "other"].append(uid)
    summary = {}
    for group, ids in groups.items():
        stats = {"n": len(ids)}
        for m, rows in cases.items():
            stats[m] = {k: mean(rows[i][k] for i in ids) for k in
                        ("em", "f1", "title_recall", "both", "passages", "abstain", "seconds")}
        stats["irag_minus_baseline"] = {k: stats["irag"][k] - stats["baseline"][k]
                                        for k in ("em", "f1")}
        stats["irag_second_round"] = sum(cases["irag"][i]["passages"] == 4 for i in ids)
        stats["irag_new_gold"] = sum(cases["irag"][i]["title_recall"] * 2 >
                                     sum(r <= 2 for r in bm25[i]["evidence_ranks"].values()) for i in ids)
        stats["paired_em"] = dict(Counter(
            f"baseline{cases['baseline'][i]['em']}_irag{cases['irag'][i]['em']}" for i in ids))
        summary[group] = stats
    return dict(summary=summary, cases=[dict(id=i, gold=refs[i]["answer"],
                baseline=cases["baseline"][i], irag=cases["irag"][i]) for i in qs])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("baseline", type=Path)
    parser.add_argument("irag", type=Path)
    parser.add_argument("--out", type=Path, default=HERE / "qa_scores.json")
    args = parser.parse_args()
    result = compare(args.baseline, args.irag)
    with args.out.open("x", encoding="utf-8") as output:
        json.dump(result, output, ensure_ascii=False, indent=2)
    print(json.dumps(result["summary"], indent=2))

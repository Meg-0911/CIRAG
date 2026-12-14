"""Tạo lại mẫu LM06 v1 và đo BM25. Chạy từ repo với duckdb, rank-bm25==0.2.2."""
import hashlib
import json
import sys
import unicodedata
from importlib.metadata import version
from pathlib import Path

import duckdb

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
DATA = ROOT / "data" / "VIMQA"
sys.path.insert(0, str(ROOT / "CIRAG_Shared_Components"))
from baseline.shared import rank_passages  # noqa: E402

ID_HASH = "670548735c1594eee264acad64c5c2a438dcb969a03ef717abe35d6fcafb6bc8"


def sha(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def clean(text):
    return " ".join(unicodedata.normalize("NFC", text).lower().split())


def select():
    files = {"train": "f7b7b7799179f6a63a54a50742c133fc6eb31982d5275b2283d065c0217f3582",
             "validation": "513691e3ef702f1ca9f7b9b944ed14751a5a0b71ed284f8bec48c8992fd1e709"}
    for name, expected in files.items():
        if hashlib.sha256((DATA / f"{name}.parquet").read_bytes()).hexdigest() != expected:
            raise ValueError(f"Khác bản VIMQA đã chốt ở tập {name}")
    train = duckdb.read_parquet(str(DATA / "train.parquet")).project("question")
    seen = {clean(q) for (q,) in train.fetchall()}
    val = duckdb.read_parquet(str(DATA / "validation.parquet"))
    rows = val.project("id, question, answer, context, supporting_facts").fetchall()
    pool = []
    for uid, question, answer, ctx, sf in rows:
        if len(set(sf["title"])) != 2 or clean(question) in seen:
            continue
        docs = dict(zip(ctx["title"], ctx["sentences"], strict=True))
        if len(docs) != 10 or len(ctx["title"]) != 10 or not question.strip() or not answer.strip():
            raise ValueError(uid)
        evidence = []
        for title, i in zip(sf["title"], sf["sent_id"], strict=True):
            if not 0 <= i < len(docs[title]) or not docs[title][i].strip():
                raise ValueError(uid)
            evidence.append(dict(title=title, sent_id=i, text=docs[title][i]))
        passages = [dict(title=t, sentences=s) for t, s in docs.items()]
        pool.append((dict(id=uid, question=question, passages=passages),
                     dict(id=uid, answer=answer, evidence=evidence)))
    pool.sort(key=lambda pair: sha("LM06-v1|" + pair[0]["id"]))
    questions, refs = map(list, zip(*pool[:100]))
    ids = [q["id"] for q in questions]
    if len(set(ids)) != 100 or sha("\n".join(ids)) != ID_HASH:
        raise ValueError("Danh sách ID khác mẫu đã duyệt")
    return questions, refs


def retrieve(questions, refs):
    if version("rank-bm25") != "0.2.2":
        raise ValueError("Cần rank-bm25==0.2.2 của TV2")
    rankings = {}
    for q in questions:
        ranked = rank_passages(q["question"], q["passages"])
        rankings[q["id"]] = [p["title"] for p in ranked]
    cases = []
    for ref in refs:
        titles = rankings[ref["id"]]
        gold = dict.fromkeys(e["title"] for e in ref["evidence"])
        ranks = {t: titles.index(t) + 1 for t in gold}
        cases.append(dict(id=ref["id"], top4=titles[:4], evidence_ranks=ranks))
    result = {"id_sha256": ID_HASH, "n": len(cases)}
    for k in (2, 4):
        hits = [sum(rank <= k for rank in c["evidence_ranks"].values()) for c in cases]
        result[f"top{k}"] = dict(found=sum(hits), total=2*len(hits),
                                  title_recall=sum(hits)/(2*len(hits)), both=hits.count(2),
                                  one=hits.count(1), neither=hits.count(0))
    print(result)
    return dict(result, cases=cases)


def main():
    questions, refs = select()
    results = retrieve(questions, refs)
    for name, data in [("validation_questions", questions), ("validation_references", refs),
                       ("bm25", results)]:
        path = HERE / f"{name}.json"
        if path.exists():
            if json.loads(path.read_text(encoding="utf-8")) != data:
                raise ValueError(f"Dữ liệu thay đổi, giữ nguyên {name}.json để kiểm tra")
        else:
            path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n",
                            encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()

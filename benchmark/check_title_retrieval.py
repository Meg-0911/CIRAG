"""Đo riêng truy xuất trên phần validation ngoài hai mẫu 100 và 200 câu."""
import json
from importlib.metadata import version

if __package__:
    from . import full, title_trial
    from .baseline.shared import rank_passages
else:
    import full, title_trial
    from baseline.shared import rank_passages


def check():
    if version("rank-bm25") != "0.2.2":
        raise ValueError("Cần rank-bm25==0.2.2")
    questions, refs = full.dataset("validation")
    remaining = set(full.remaining_validation(refs))
    cases = []
    for q in questions:
        uid = q["id"]
        if uid not in remaining:
            continue
        old = [p["title"] for p in rank_passages(q["question"], q["passages"])]
        new = full.title_order(q["question"], old)
        confirm = full.is_confirmation(q["question"])
        gold = {e["title"] for e in refs[uid]["evidence"]}
        cases.append(dict(id=uid, confirm=confirm, n=len(gold),
                          bm25=max(old.index(t)+1 for t in gold),
                          title=max(new.index(t)+1 for t in gold)))
    summary = {}
    for name, subset in (("all", cases), ("one", [c for c in cases if c["n"] == 1]),
                         ("two", [c for c in cases if c["n"] == 2])):
        group = dict(n=len(subset), confirm=sum(c["confirm"] for c in subset))
        for k in (2, 4):
            old = {c["id"] for c in subset if c["bm25"] <= k}
            stats = dict(bm25=len(old))
            for m in ("title", "conditional"):
                hits = {c["id"] for c in subset
                        if c["title" if m=="title" or c["confirm"] else "bm25"] <= k}
                stats[m] = dict(total=len(hits), gained=len(hits-old), lost=len(old-hits))
            group[f"top{k}"] = stats
        summary[name] = group
    return dict(summary=summary, cases=cases)


if __name__ == "__main__":
    result = check()
    target = title_trial.RUN.parent/"title_retrieval703.json"
    if target.exists():
        if title_trial.read(target) != result:
            raise ValueError("Khác kết quả đã lưu")
    else:
        target.write_text(json.dumps(result, indent=2), encoding="utf8")
    print(result["summary"])

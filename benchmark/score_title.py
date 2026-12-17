"""Chấm thử nghiệm ưu tiên tiêu đề trên 200 câu, ghép theo ID không dùng nhãn để chọn nhánh."""
from collections import Counter
from statistics import mean
from zipfile import ZipFile
import json
import math

if __package__:
    from .title_trial import ROOT, RUN, source, read, score, full
else:
    from title_trial import ROOT, RUN, source, read, score, full

METHODS = ("baseline", "v1", "control", "v2", "v3")


def check_batch(changed, order, path):
    with ZipFile(path) as z:
        config = json.loads(z.read("config.json"))
        rows = score.index(json.loads(z.read("rows.json")), [q["id"] for q in changed])
    with ZipFile(RUN/"TV3_validation200.zip") as z:
        old = json.loads(z.read("config.json"))
    expected = score.sha(json.dumps(changed, ensure_ascii=False, sort_keys=True))
    if (config["questions_sha256"] != expected or not config["title_first"] or not config["v3"]
            or config["split"] != "title200" or config["versions"] != old["backend"]
            or any(config[k]!=old[k] for k in ("limits","bm25","extract","plan"))
            or any(config["model"][k]!=v for k,v in old["model"].items() if k!="device_map")):
        raise ValueError("Khác cấu hình đã khóa")
    for q in changed:
        uid = q["id"]
        row = rows[uid]
        trace = row["trace"]
        steps = trace["steps"]
        titles = [t for step in steps for t in step["titles"]]
        docs = {p["title"]:p["sentences"] for p in q["passages"]}
        if (row["ranking"]!=order[uid] or titles[:2]!=order[uid][:2] or
                len(titles) not in (2,4) or len(set(titles))!=len(titles) or
                trace["sources"]!={t:docs[t] for t in titles} or
                trace["prediction"]!=row["v1"]["prediction"] or trace["question"]!=q["question"]):
            raise ValueError(uid)
        query=q["question"]
        for step in steps:
            if step["query"]!=query or len(step["titles"])!=2:
                raise ValueError(uid)
            for f in step["selected"]:
                if (f not in step["candidates"] or f["title"] not in step["titles"] or
                        not 0<=f["sent_id"]<len(docs[f["title"]])):
                    raise ValueError(uid)
            query=step["next_query"]
        for k in METHODS:
            p=row[k]
            expected_titles=order[uid][:4] if k=="baseline" else titles
            if (p["id"]!=uid or not p["prediction"].strip() or p["retrieved_titles"]!=expected_titles
                    or not math.isfinite(p["elapsed_seconds"]) or p["elapsed_seconds"]<=0):
                raise ValueError((uid,k))
        refused = score.normalize(trace["prediction"])==score.ABSTAIN
        answer = row["control" if refused else "v1"]["prediction"]
        if row["v2"]["prediction"]!=answer:
            raise ValueError(uid)
        need = refused and bool(full.v3.source_passages(q,steps))
        if need != bool(row.get("sentence","").strip()):
            raise ValueError(uid)
        if need and score.normalize(row["sentence"])!=score.ABSTAIN:
            answer=row["sentence"]
        if row["v3"]["prediction"]!=answer:
            raise ValueError(uid)
    return rows


def retrieval(qs, refs, before, after):
    results={}
    for k in (2,4):
        counts=Counter()
        for q in qs:
            uid=q["id"]
            gold={e["title"] for e in refs[uid]["evidence"]}
            old=before[uid]["trace"]["ranking"][:k]
            new=after[uid][:k]
            counts["reordered"]+=int(new!=old)
            counts["set_changed"]+=int(set(new)!=set(old))
            counts["old_both"]+=int(gold.issubset(old))
            counts["new_both"]+=int(gold.issubset(new))
            counts["gained"]+=int(gold.issubset(new) and not gold.issubset(old))
            counts["lost"]+=int(gold.issubset(old) and not gold.issubset(new))
        results[f"top{k}"]=dict(counts)
    return results


def merge(qs,base,order,batch):
    _,v1rows=full.v3.inputs()
    ids=[q["id"] for q in qs]
    v3=score.index(read(RUN/"v3_scores.json")["cases"],ids)
    before={}
    after={}
    for i in ids:
        old=v1rows[i]
        before[i]=dict(baseline=base[i]["baseline"], v1=old["v1"], control=old["control"],
                       v2=old["v2"], v3=dict(old["v1"],prediction=v3[i]["prediction"],
                                            elapsed_seconds=v3[i]["seconds"]))
        after[i]=dict(before[i])
        if i in batch:
            after[i]["baseline"]=batch[i]["baseline"]
            if order[i][:2]!=base[i]["trace"]["ranking"][:2]:
                after[i].update({k:batch[i][k] for k in METHODS if k!="baseline"})
    return before,after


def route(row):
    """Mô phỏng trả lời bằng baseline trước. Tách riêng ngân sách khi phải đọc thêm đoạn."""
    base=row["baseline"]
    if score.normalize(base["prediction"])!=score.ABSTAIN:
        return base
    v3=row["v3"]
    titles=list(dict.fromkeys(base["retrieved_titles"]+v3["retrieved_titles"]))
    return dict(v3,retrieved_titles=titles,
                elapsed_seconds=base["elapsed_seconds"]+v3["elapsed_seconds"])


def report(qs,base,order,before,after):
    ids=[q["id"] for q in qs]
    conditional={q["id"]:(after if full.is_confirmation(q["question"]) else before)[q["id"]]
                 for q in qs}
    refs=score.index(read(ROOT/"confirm/validation200_references.json"),ids)
    scored={}
    for prefix,rows in (("bm25",before),("title",after),("conditional",conditional)):
        for k in METHODS:
            scored[prefix+"_"+k]=score.evaluate({i:rows[i][k] for i in ids},refs)
        scored[prefix+"_route"]=score.evaluate({i:route(rows[i]) for i in ids},refs)
        scored[prefix+"_four"]=score.evaluate({i:full.replay_four(rows[i]) for i in ids},refs)
    groups={"all":ids,"binary":[],"other":[]}
    for i in ids:
        groups["binary" if score.normalize(refs[i]["answer"]) in score.BINARY else "other"].append(i)
    summary={}
    for g,subset in groups.items():
        summary[g]={"n":len(subset)}
        for method,data in scored.items():
            summary[g][method]={key:mean(data[i][key] for i in subset)
                                for key in ("em","f1","abstain","both","seconds","passages")}
            summary[g][method]["over_four"]=sum(data[i]["passages"]>4 for i in subset)
    comparisons=[("title_"+k,"bm25_"+k) for k in ("baseline","v3","route","four")]
    comparisons += [("title_four","bm25_v3"),("title_four","title_baseline")]
    comparisons += [("conditional_four",k) for k in ("bm25_v3","conditional_baseline",
                                                      "conditional_v3","bm25_four","title_four")]
    comparisons += [("conditional_v3","bm25_v3")]
    comparisons += [("title_v3","title_baseline"),("title_route","title_baseline"),
                    ("bm25_route","bm25_baseline")]
    paired={x+"_vs_"+y:full.paired_em(scored,ids,x,y) for x,y in comparisons}
    return dict(retrieval=retrieval(qs,refs,base,order),summary=summary,paired=paired,
                cases=[dict(id=i,methods={m:dict(prediction=data[i]["prediction"],
                       em=data[i]["em"],f1=data[i]["f1"]) for m,data in scored.items()}) for i in ids])


if __name__=="__main__":
    qs,base,order,changed=source()
    batch=check_batch(changed,order,RUN/"lm06_title200_01.zip")
    before,after=merge(qs,base,order,batch)
    result=report(qs,base,order,before,after)
    target=RUN/"title_scores.json"
    if target.exists():
        if read(target)!=result:
            raise ValueError("Khác bản đã lưu")
    else:
        target.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding="utf8")
    print(json.dumps(result["summary"]["all"],indent=2))
    print(result["paired"])

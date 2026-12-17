"""Đối chiếu 97 đầu ra và dựng V3 cho toàn bộ 200 ID validation."""
import json
import math
import random
from statistics import mean
from zipfile import ZipFile

if __package__:
    from .v3 import RUN, SOURCE, inputs, baseline_prompt, score
else:
    from v3 import RUN, SOURCE, inputs, baseline_prompt, score


def evaluate():
    tasks, old = inputs()
    data = json.loads((RUN/"sentence.json").read_bytes())
    config = data["config"]
    if config["sha256"]!=score.sha(json.dumps(tasks,ensure_ascii=False,sort_keys=True)):
        raise ValueError("Sai dữ liệu câu nguồn")
    with ZipFile(RUN/"TV3_validation200.zip") as z:
        v1 = json.loads(z.read("config.json"))
    for key,value in v1["model"].items():
        if key!="device_map" and config["model"][key]!=value:
            raise ValueError(key)
    if config["versions"]["transformers"]!=v1["backend"]["transformers"]:
        raise ValueError("Khác phiên bản Transformers")
    pred = score.index(data["rows"], [q["id"] for q in tasks])
    for q in tasks:
        p=pred[q["id"]]
        if (score.sha(baseline_prompt(q["question"],q["passages"]))!=p["prompt_sha256"]
                or not p["prediction"].strip() or not math.isfinite(p["seconds"]) or p["seconds"]<=0):
            raise ValueError(q["id"])
    refs=score.index(json.loads((SOURCE/"validation200_references.json").read_bytes()),old)
    previous=score.index(json.loads((RUN/"scores.json").read_bytes())["cases"],old)
    rows=[]
    for uid,row in old.items():
        sentence=pred.get(uid)
        stage="triple"
        answer=row["v1"]["prediction"]
        seconds=row["v1"]["elapsed_seconds"]
        if score.normalize(answer)==score.ABSTAIN:
            if sentence:
                seconds+=sentence["seconds"]
                answer=sentence["prediction"]
                stage="sentence"
            if score.normalize(answer)==score.ABSTAIN:
                stage="passage"
                answer=row["control"]["prediction"]
                seconds+=row["control"]["elapsed_seconds"]
        em,f1=score.scores(answer,refs[uid]["answer"])
        rows.append(dict(id=uid,stage=stage,prediction=answer,em=em,f1=f1,
                         abstain=int(score.normalize(answer)==score.ABSTAIN),
                         seconds=seconds,binary=score.normalize(refs[uid]["answer"]) in score.BINARY))
    def stats(group):
        return dict(n=len(group),**{k:mean(r[k] for r in group)
                                    for k in ("em","f1","abstain","seconds")})
    summary=dict(all=stats(rows),binary=stats([r for r in rows if r["binary"]]),
                 other=stats([r for r in rows if not r["binary"]]))
    summary["stage"]={k:sum(r["stage"]==k for r in rows) for k in ("triple","sentence","passage")}
    for method in ["baseline","v2","control"]:
        delta=[r["em"]-previous[r["id"]][method]["em"] for r in rows]
        rng=random.Random(42)
        dist=sorted(sum(rng.choices(delta,k=len(rows)))/len(rows) for _ in range(10000))
        summary["vs_"+method]=dict(gained=delta.count(1),lost=delta.count(-1),
                                    em_delta=mean(delta),ci95=[dist[249],dist[9749]])
    return dict(summary=summary,cases=rows)


if __name__=="__main__":
    result=evaluate()
    target=RUN/"v3_scores.json"
    if target.exists() and json.loads(target.read_bytes())!=result:
        raise ValueError("Kết quả khác bản đã lưu")
    if not target.exists():
        target.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding="utf8")
    print(json.dumps(result["summary"],indent=2))

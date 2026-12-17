"""Kiểm tra và chấm hai ZIP validation 200 câu trên máy trưởng nhóm, không tải mô hình."""
import argparse
import json
import math
from random import Random
from pathlib import Path
from statistics import mean
import sys
from zipfile import ZipFile

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
import score
from baseline.shared import baseline_prompt, MODEL_REVISION, MODEL_ID, SYSTEM_PROMPT


def load(name):
    return json.loads((HERE/f"validation200_{name}.json").read_bytes())


def require(ok, label):
    if not ok:
        raise ValueError(label)


def paired(rows, ids, other):
    delta = [rows["v2"][i]["em"] - rows[other][i]["em"] for i in ids]
    rng = Random(42)
    samples = sorted(sum(rng.choices(delta, k=len(ids))) / len(ids) for _ in range(10000))
    return dict(v2_only=delta.count(1), other_only=delta.count(-1),
                em_delta=mean(delta), ci95=[samples[249], samples[9749]])


def check(paths, report=None):
    manifest=load("manifest")
    ids=manifest["ids"]
    require(len(ids)==len(set(ids))==200 and score.sha("\n".join(ids))==manifest["ids_sha256"],"Sai danh sách ID")
    questions=load("questions")
    require(score.sha(json.dumps(questions,ensure_ascii=False,sort_keys=True))==manifest["questions_sha256"],"Sai mẫu")
    qs=score.index(questions,ids)
    refs=score.index(load("references"),ids)
    predictions={}
    for role,path in zip(("TV2","TV3"),paths,strict=True):
        with ZipFile(path) as z:
            cfg=json.loads(z.read("config.json"))
            rows=score.index(json.loads(z.read("rows.json")),ids)
        m=cfg["model"]
        require(cfg["role"]==role and cfg["split"]=="validation" and
                cfg["questions_sha256"]==manifest["questions_sha256"],role)
        require(m["model"]==MODEL_ID and m["revision"]==MODEL_REVISION and
                m["dtype"]=="torch.float16" and m["system_prompt"]==SYSTEM_PROMPT and
                not m["do_sample"] and m["num_beams"]==1 and m["max_new_tokens"]==96 and
                cfg["backend"]["rank-bm25"]=="0.2.2" and cfg["backend"]["transformers"]=="4.57.3"
                and cfg["bm25"]==dict(k1=1.5,b=.75,epsilon=.25),"Sai cấu hình "+role)
        if role=="TV3":
            with ZipFile(HERE.parent/"results/irag_validation.zip") as z:
                old=json.loads(z.read("irag_config.json"))
            require(all(cfg[k]==old[k] for k in ("extract","plan","limits")),"Sai prompt V1")
        for uid in ids:
            row=rows[uid]
            trace=row["trace"]
            q=qs[uid]
            docs={p["title"]:p for p in q["passages"]}
            for key in (["baseline"] if role=="TV2" else ["v1","control","v2"]):
                p=row[key]
                titles=p["retrieved_titles"]
                require(p["id"]==uid and p["prediction"].strip() and math.isfinite(p["elapsed_seconds"])
                        and p["elapsed_seconds"]>0 and set(titles)<=docs.keys()
                        and len(set(titles))==len(titles) and len(titles) in (2,4),key+" "+uid)
                predictions.setdefault(key,{})[uid]=p
            require(trace["id"]==uid and trace["prediction"]==row["baseline" if role=="TV2" else "v1"]["prediction"],uid)
            expected=baseline_prompt(q["question"],[docs[t] for t in titles])
            if role=="TV2":
                require(len(titles)==4 and trace["ranking"][:4]==titles and
                        sorted(trace["ranking"])==sorted(docs) and trace["prompt"]==expected,uid)
            else:
                v1,ctrl,v2=row["v1"],row["control"],row["v2"]
                steps=trace["steps"]
                require(titles==ctrl["retrieved_titles"]==v1["retrieved_titles"]==
                        [t for s in steps for t in s["titles"]] and row["control_prompt"]==expected
                        and titles[:2]==predictions["baseline"][uid]["retrieved_titles"][:2],uid)
                query=q["question"]
                for step in steps:
                    require(len(step["titles"])==2 and step["query"]==query,uid)
                    query=step["next_query"]
                    for f in step["selected"]:
                        require(f in step["candidates"] and f["title"] in step["titles"]
                                and 0<=f["sent_id"]<len(docs[f["title"]]["sentences"]),uid)
                fallback=score.normalize(v1["prediction"])==score.ABSTAIN
                require(row["fallback"]==fallback and v2["prediction"]==(ctrl if fallback else v1)["prediction"]
                        and math.isclose(v2["elapsed_seconds"],v1["elapsed_seconds"]+
                                         (ctrl["elapsed_seconds"] if fallback else 0)),uid)
    rows = {key: score.evaluate(data, refs) for key, data in predictions.items()}
    def summarize(group):
        return {key: {m: mean(cases[i][m] for i in group)
                      for m in ("em", "f1", "both", "abstain", "seconds")}
                for key, cases in rows.items()}
    summary = summarize(ids)
    if report:
        binary = {i for i in ids if score.normalize(refs[i]["answer"]) in score.BINARY}
        result = dict(n=len(ids), n_binary=len(binary), all=summary,
                      binary=summarize(binary), other=summarize(set(ids)-binary),
                      v2_vs={k: paired(rows, ids, k) for k in ("baseline", "control")},
                      cases=[dict(id=i, gold=refs[i]["answer"],
                                  **{k:v[i] for k,v in rows.items()}) for i in ids])
        if report.exists():
            require(json.loads(report.read_bytes()) == result, "Kết quả khác tệp đã lưu")
        else:
            with report.open("x", encoding="utf8") as f:
                json.dump(result, f, ensure_ascii=False, indent=2)
    return summary


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("tv2",type=Path)
    parser.add_argument("tv3",type=Path)
    parser.add_argument("--report", type=Path)
    args=parser.parse_args()
    print(json.dumps(check([args.tv2,args.tv3],args.report),indent=2))

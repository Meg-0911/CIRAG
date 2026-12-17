"""Tạo notebook theo lô và chấm toàn bộ một split VIMQA trên máy."""
import argparse
import inspect
import json
import math
import random
from pathlib import Path
from statistics import mean
from zipfile import ZipFile

if __package__:
    from . import v3, score
else:
    import v3, score

ROOT=v3.ROOT
METHODS=("baseline","v1","control","v2")
N=1003


def title_order(question, ranking):
    """Ưu tiên tiêu đề từ hai token khớp nguyên cụm, giữ thứ tự BM25 trong mỗi nhóm."""
    text = " " + score.normalize(question) + " "
    def hit(title):
        phrase = score.normalize(title)
        return len(phrase.split()) >= 2 and " " + phrase + " " in text
    return sorted(ranking, key=hit, reverse=True)


def is_confirmation(question):
    return score.normalize(question).split()[-2:] == ["phải", "không"]


def title_rank(query, passages, top_k=None, excluded_titles=()):
    if excluded_titles or (CONFIRM_ONLY and not is_confirmation(query)):
        return rank_passages(query, passages, top_k, excluded_titles)
    ranked = rank_passages(query, passages)
    docs = {p["title"]:p for p in ranked}
    order = title_order(query, docs)
    return [dict(docs[t],rank=k) for k,t in enumerate(order[:top_k],1)]


def enable_extraction_cache(model, extract_prompt):
    """Chỉ dùng trong một phiên greedy, một mô hình và một lô dữ liệu."""
    from functools import lru_cache
    generate = model.generate
    memo = lru_cache(maxsize=512)(generate)

    def dispatch(prompt, system=None, limit=None):
        if system is None:
            return generate(prompt)
        if system == extract_prompt:
            return memo(prompt, system, limit)
        return generate(prompt, system, limit)

    model.generate = dispatch
    return memo


def dataset(split):
    import duckdb
    if split not in ("validation","test"):
        raise ValueError(split)
    file=ROOT.parent/"data/VIMQA"/f"{split}.parquet"
    rows=duckdb.read_parquet(str(file)).project("id, question, answer, context, supporting_facts").fetchall()
    qs,refs=[],{}
    for uid,q,a,ctx,sf in rows:
        docs=dict(zip(ctx["title"],ctx["sentences"],strict=True))
        if uid in refs or len(docs)!=10 or len(ctx["title"])!=10 or not a.strip() or not q.strip():
            raise ValueError(uid)
        ev=[]
        for title,i in zip(sf["title"],sf["sent_id"],strict=True):
            if not 0<=i<len(docs[title]) or not docs[title][i].strip():
                raise ValueError(uid)
            ev.append(dict(title=title,sent_id=i))
        if len(set(sf["title"])) not in (1,2):
            raise ValueError(uid)
        refs[uid]=dict(answer=a,evidence=ev)
        qs.append(dict(id=uid,question=q,passages=[dict(title=t,sentences=s) for t,s in docs.items()]))
    if len(qs)!=N:
        raise ValueError("Sai kích thước tập")
    return qs,refs


def solve(q,model,include_v3,alternate=False):
    if alternate:
        base,base_trace=conditional_baseline(q,model)
        if normalize(base["prediction"])!=ABSTAIN:
            return dict(id=q["id"],baseline=base,ranking=base_trace["ranking"])
        first,trace=conditional_infer(q,model)
    else:
        base,base_trace=baseline(q,model)
        first,trace=infer(q,model)
    docs={p["title"]:p for p in q["passages"]}
    model.synchronize()
    start=time.perf_counter()
    prompt=baseline_prompt(q["question"],[docs[t] for t in first["retrieved_titles"]])
    reused=prompt==base_trace["prompt"]
    answer=base["prediction"] if reused else model.generate(prompt)
    model.synchronize()
    # Khi tái sử dụng, thời gian baseline là xấp xỉ chi phí đọc lại.
    cost=base["elapsed_seconds"] if reused else time.perf_counter()-start
    control=dict(first,prediction=answer,elapsed_seconds=cost)
    fallback=normalize(first["prediction"])==ABSTAIN
    v2=dict(control if fallback else first)
    v2["elapsed_seconds"]=first["elapsed_seconds"]+(cost if fallback else 0)
    result=dict(id=q["id"],baseline=base,v1=first,control=control,v2=v2,
                trace=trace,ranking=base_trace["ranking"],reused=reused)
    if include_v3:
        third=dict(v2)
        sources=source_passages(q,trace["steps"]) if fallback else []
        if sources:
            model.synchronize()
            start=time.perf_counter()
            sentence=model.generate(baseline_prompt(q["question"],sources))
            model.synchronize()
            extra=time.perf_counter()-start
            if not sentence.strip():
                raise ValueError(q["id"])
            result.update(sentence=sentence,sentence_seconds=extra)
            if normalize(sentence)!=ABSTAIN:
                third=dict(first,prediction=sentence)
            third["elapsed_seconds"]+=extra
        result["v3"]=third
    if not answer.strip():
        raise ValueError(q["id"])
    return result


def run_batches(tasks,model,config):
    import zipfile
    import shutil
    memo = enable_extraction_cache(model, EXTRACT) if config.get("cache_extract") else None
    for offset in range(0,len(tasks),100):
        if memo is not None:
            memo.cache_clear()
        group=tasks[offset:offset+100]
        n=config["first"]+offset//100
        name=f'lm06_{config["split"]}_{n:02d}.zip'
        path=Path(name)
        if not path.exists() and Path("/kaggle/input").exists():
            matching=list(Path("/kaggle/input").rglob(name))
            if len(matching)>1:
                raise ValueError(name)
            if matching:
                shutil.copyfile(matching[0],path)
        meta=dict(config,first=n,questions_sha256=sha(json.dumps(group,ensure_ascii=False,sort_keys=True)))
        rows=[]
        if path.exists():
            with zipfile.ZipFile(path) as z:
                if json.loads(z.read("config.json"))!=meta:
                    raise ValueError("Khác cấu hình "+name)
                rows=json.loads(z.read("rows.json"))
            if [r["id"] for r in rows]!=[q["id"] for q in group[:len(rows)]]:
                raise ValueError("Sai thứ tự "+name)
        for q in group[len(rows):]:
            hits = memo.cache_info().hits if memo is not None else 0
            result = solve(q,model,config["v3"])
            if config.get("with_hybrid") and is_confirmation(q["question"]):
                old = result["ranking"]
                if title_order(q["question"],old)[:4] != old[:4]:
                    result["conditional"] = solve(q,model,True,alternate=True)
            if memo is not None:
                result["extract_hits"] = memo.cache_info().hits - hits
            rows.append(result)
            tmp=path.with_suffix(".tmp")
            with zipfile.ZipFile(tmp,"w",zipfile.ZIP_DEFLATED) as z:
                for k,value in [("config",meta),("rows",rows)]:
                    z.writestr(k+".json",json.dumps(value,ensure_ascii=False))
            tmp.replace(path)
            if len(rows)%10==0 or len(rows)==len(group):
                print(name,len(rows),flush=True)


def make_notebook(args, tasks, title):
    src=["".join(c["source"]) for c in json.loads((ROOT/"LM06_VIMQA.ipynb").read_bytes())["cells"]]
    baseline="def baseline("+src[8].split("def baseline(")[1].split("def run(")[0]
    code="\n".join(inspect.getsource(f) for f in
                   (score.normalize,score.sha,v3.source_passages,enable_extraction_cache,solve,run_batches))
    infer_code=src[6]
    hybrid=getattr(args,"with_hybrid",False)
    if hybrid and (not args.v3 or args.title_first or args.title_yesno):
        raise ValueError("--with-hybrid cần --v3 và BM25 gốc")
    if args.title_first or args.title_yesno or hybrid:
        code+=f"\nCONFIRM_ONLY = {args.title_yesno or hybrid}\n"
        code+="\n"+inspect.getsource(is_confirmation).replace("score.normalize(", "normalize(")
        code+="\n"+inspect.getsource(title_order).replace("score.normalize(", "normalize(")
        code+="\n"+inspect.getsource(title_rank)
        if hybrid:
            extra_baseline=baseline.replace("def baseline(", "def conditional_baseline(")
            extra_infer="def conditional_infer("+infer_code.split("def infer(",1)[1]
            code+="\n"+(extra_baseline+"\n"+extra_infer).replace("rank_passages(", "title_rank(")
        else:
            baseline=baseline.replace("rank_passages(", "title_rank(")
            infer_code=infer_code.replace("rank_passages(", "title_rank(")
    setup=f'''from importlib.metadata import version
ABSTAIN={score.ABSTAIN!r}
model=QwenGenerator()
config=dict(split={args.split!r},first={args.first},v3={args.v3},model=model.info,
            title_first={args.title_first},
            title_yesno={args.title_yesno},
            with_hybrid={hybrid},
            cache_extract={getattr(args,"cache_extract",False)},
            versions={{k:version(k) for k in packages}}, torch=str(torch.__version__),
            gpu=torch.cuda.get_device_name(),extract=EXTRACT,plan=PLAN,limits=[640,192,96],
            bm25=dict(k1=1.5,b=0.75,epsilon=0.25))
run_batches(tasks,model,config)'''
    v3.notebook(args.folder,args.owner,title,title.lower().replace(" ","-"),
                "Mỗi ZIP chứa tối đa 100 ID. Đính kèm ZIP cũ trong Kaggle Input để tiếp tục.",
                [src[5],infer_code,baseline,code,v3.embed(tasks),setup])


def build(args):
    qs,_=dataset(args.split)
    if not 1<=args.first<=args.last<=11:
        raise ValueError("Chọn lô 1–11")
    tasks=qs[(args.first-1)*100:args.last*100]
    title=f"LM06 Full {args.split} {args.first:02d} {args.last:02d}"
    if args.title_first:
        title+=" Title"
    if args.title_yesno:
        title+=" Confirm"
    if args.cache_extract:
        title+=" Cache"
    if getattr(args,"with_hybrid",False):
        title+=" Hybrid"
    make_notebook(args,tasks,title)


def paired_em(scored, ids, method, other):
    diff = [scored[method][uid]["em"] - scored[other][uid]["em"] for uid in ids]
    rng = random.Random(42)
    values = sorted(sum(rng.choices(diff, k=len(ids))) / len(ids) for _ in range(10000))
    return dict(gained=diff.count(1), lost=diff.count(-1), delta=mean(diff),
                ci95=[values[249], values[9749]])


def replay_four(row):
    """Mô phỏng dừng trước lượt đọc vượt top 4. Chi phí tính dư cả V3 nếu đã gọi."""
    base = row["baseline"]
    if score.normalize(base["prediction"]) != score.ABSTAIN:
        return base
    third = row["v3"]
    allowed = set(third["retrieved_titles"]).issubset(base["retrieved_titles"])
    return dict(base, prediction=third["prediction"] if allowed else base["prediction"],
                elapsed_seconds=base["elapsed_seconds"] + third["elapsed_seconds"])


def evaluate(split,folder):
    questions,refs=dataset(split)
    rows={}
    frozen=None
    for n in range(1,12):
        group=questions[(n-1)*100:n*100]
        with ZipFile(folder/f"lm06_{split}_{n:02d}.zip") as z:
            config=json.loads(z.read("config.json"))
            batch=score.index(json.loads(z.read("rows.json")),[q["id"] for q in group])
        if (config["split"]!=split or config["first"]!=n or
                config["questions_sha256"]!=score.sha(json.dumps(group,ensure_ascii=False,sort_keys=True))):
            raise ValueError(n)
        signature={k:v for k,v in config.items() if k not in ("first","questions_sha256","gpu")}
        if frozen is None:
            frozen=signature
        if signature!=frozen:
            raise ValueError("Trộn cấu hình")
        rows.update(batch)
    methods=METHODS+(("v3",) if frozen["v3"] else ())
    def validate(q,r):
        uid=q["id"]
        t=r["trace"]
        names=[p["title"] for p in q["passages"]]
        picked=[title for step in t["steps"] for title in step["titles"]]
        if (sorted(r["ranking"])!=sorted(names) or len(picked) not in (2,4)
                or len(set(picked))!=len(picked) or not set(picked)<=set(names)
                or picked[:2]!=r["ranking"][:2] or t["prediction"]!=r["v1"]["prediction"]):
            raise ValueError(uid)
        for k in methods:
            p=r[k]
            expected=r["ranking"][:4] if k=="baseline" else picked
            if (p["id"]!=uid or not p["prediction"].strip() or p["retrieved_titles"]!=expected
                    or not math.isfinite(p["elapsed_seconds"]) or p["elapsed_seconds"]<=0):
                raise ValueError((uid,k))
        fallback=score.normalize(t["prediction"])==score.ABSTAIN
        if r["v2"]["prediction"]!=r["control" if fallback else "v1"]["prediction"]:
            raise ValueError(uid)
        if frozen["v3"]:
            needed=fallback and bool(v3.source_passages(q,t["steps"]))
            if needed!=bool(r.get("sentence","").strip()):
                raise ValueError(uid)
            sentence=r.get("sentence",score.ABSTAIN)
            expected=r["v2"]["prediction"] if score.normalize(sentence)==score.ABSTAIN else sentence
            if r["v3"]["prediction"]!=expected:
                raise ValueError(uid)
    hybrid_rows={}
    for q in questions:
        uid=q["id"]
        r=rows[uid]
        validate(q,r)
        if frozen.get("with_hybrid"):
            old=r["ranking"]
            order=title_order(q["question"],old) if is_confirmation(q["question"]) else old
            changed=order[:4]!=old[:4]
            if changed!=("conditional" in r):
                raise ValueError(uid)
            alt=r.get("conditional",r)
            base=alt["baseline"]
            if (alt["id"]!=uid or base["id"]!=uid or base["retrieved_titles"]!=order[:4]
                    or not base["prediction"].strip() or not math.isfinite(base["elapsed_seconds"])
                    or base["elapsed_seconds"]<=0 or (changed and alt["ranking"]!=order)):
                raise ValueError(uid)
            if changed and score.normalize(base["prediction"])==score.ABSTAIN:
                validate(q,alt)
            hybrid_rows[uid]=alt
    scored={k:score.evaluate({uid:r[k] for uid,r in rows.items()},refs) for k in methods}
    if hybrid_rows:
        scored["conditional_baseline"]=score.evaluate({i:r["baseline"] for i,r in hybrid_rows.items()},refs)
        scored["hybrid"]=score.evaluate({i:replay_four(r) for i,r in hybrid_rows.items()},refs)
        methods+=("conditional_baseline","hybrid")
    groups={"all":list(refs)}
    for n in (1,2):
        groups[f"titles_{n}"]=[i for i,r in refs.items() if len({e["title"] for e in r["evidence"]})==n]
    for label in ("đúng","không","other"):
        groups[label]=[i for i,r in refs.items() if
                       (score.normalize(r["answer"]) if score.normalize(r["answer"]) in score.BINARY else "other")==label]
    if split=="validation":
        groups["remaining_703"]=remaining_validation(refs)
    if split=="test":
        import duckdb
        import unicodedata
        def clean(q):
            return " ".join(unicodedata.normalize("NFC",q).lower().split())
        seen=set()
        for name in ("train","validation"):
            table=duckdb.read_parquet(str(ROOT.parent/"data/VIMQA"/f"{name}.parquet"))
            seen.update(clean(q) for q, in table.project("question").fetchall())
        two=set(groups["titles_2"])
        groups["two_unseen"]=[q["id"] for q in questions if q["id"] in two
                              and clean(q["question"]) not in seen]
    summary={}
    for group,ids in groups.items():
        summary[group]={"n":len(ids)}
        for k in methods:
            metrics={m:mean(scored[k][i][m] for i in ids)
                     for m in ("em","f1","title_recall","abstain","seconds")}
            metrics["all_titles"]=mean(scored[k][i]["both"] for i in ids)
            summary[group][k]=metrics
    paired={"v2_vs_"+k:paired_em(scored, list(refs), "v2", k) for k in ("baseline","control")}
    if hybrid_rows:
        paired.update({"hybrid_vs_"+k:paired_em(scored,list(refs),"hybrid",k)
                       for k in ("baseline","conditional_baseline","v3")})
    if frozen["v3"]:
        paired.update({"v3_vs_"+k:paired_em(scored, list(refs), "v3", k)
                       for k in ("baseline","control","v2")})
    report = dict(split=split,config=frozen,extract_hits=sum(r.get("extract_hits",0) for r in rows.values()),
                  summary=summary,paired=paired,cases=scored)
    if frozen["v3"]:
        routed = score.evaluate({i:replay_four(row) for i,row in rows.items()},refs)
        report["replay_four"] = {
            name: {k:mean(routed[i][k] for i in ids) for k in ("em","f1","abstain")}
            for name,ids in groups.items()
        }
        report["replay_four"]["vs_v3"] = paired_em(
            {"route":routed,"v3":scored["v3"]},list(refs),"route","v3")
        for name in ("all","remaining_703","two_unseen"):
            if name in groups:
                report["replay_four"][name]["vs_baseline"] = paired_em(
                    {"route":routed,"baseline":scored["baseline"]},groups[name],"route","baseline")
    return report


def remaining_validation(refs):
    used = {q["id"] for q in json.loads((ROOT/"validation_questions.json").read_bytes())}
    used.update(json.loads((ROOT/"confirm/validation200_manifest.json").read_bytes())["ids"])
    if len(refs)!=N or len(used)!=300 or not used.issubset(refs):
        raise ValueError("Sai mẫu loại trừ trên validation")
    return [uid for uid in refs if uid not in used]


if __name__=="__main__":
    import sys
    sys.stdout.reconfigure(encoding="utf8")
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action",choices=["build","score"])
    parser.add_argument("split",choices=["validation","test"])
    parser.add_argument("folder",type=Path)
    parser.add_argument("--owner")
    parser.add_argument("--first",type=int,default=1)
    parser.add_argument("--last",type=int,default=11)
    parser.add_argument("--v3",action="store_true")
    parser.add_argument("--with-hybrid",action="store_true")
    titles=parser.add_mutually_exclusive_group()
    titles.add_argument("--title-first",action="store_true")
    titles.add_argument("--title-yesno",action="store_true")
    parser.add_argument("--cache-extract",action="store_true")
    args=parser.parse_args()
    if args.action=="build":
        if not args.owner:
            parser.error("Cần --owner để tạo notebook")
        build(args)
    else:
        report=evaluate(args.split,args.folder)
        with (args.folder/f"{args.split}_scores.json").open("x",encoding="utf8") as f:
            json.dump(report,f,ensure_ascii=False,indent=2)
        print(report["summary"]["all"])

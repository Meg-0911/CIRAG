"""Chuẩn bị mẫu thử train và khóa ID validation. Không chạy mô hình."""
import hashlib
import json
from pathlib import Path
import unicodedata
import duckdb

HERE = Path(__file__).resolve().parent
DATA = HERE.parents[1] / "data/VIMQA"


def sha(text):
    return hashlib.sha256(text.encode()).hexdigest()


def clean(text):
    return " ".join(unicodedata.normalize("NFC", text).lower().split())


def load(split):
    return duckdb.read_parquet(str(DATA / f"{split}.parquet")).project(
        "id, question, answer, context, supporting_facts").fetchall()


def save(name, data):
    path = HERE / name
    if path.exists():
        if json.loads(path.read_bytes()) != data:
            raise ValueError(f"Khác dữ liệu đã khóa {name}")
        return
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False)+"\n",
                    encoding="utf8", newline="\n")


def export(rows):
    qs, refs = [], []
    for uid, q, a, ctx, sf in rows:
        docs = dict(zip(ctx["title"],ctx["sentences"], strict=True))
        assert len(docs)==len(ctx["title"])==10 and q.strip() and a.strip()
        evidence = []
        for t,i in zip(sf["title"],sf["sent_id"], strict=True):
            assert 0 <= i < len(docs[t]) and docs[t][i].strip()
            evidence.append(dict(title=t, sent_id=i, text=docs[t][i]))
        qs.append(dict(id=uid, question=q, passages=[dict(title=t,sentences=s) for t,s in docs.items()]))
        refs.append(dict(id=uid, answer=a, evidence=evidence))
    return qs, refs


def main():
    train = load("train")
    val = load("validation")
    used = {clean(r[1]) for r in train}
    train_ids = {r[0] for r in train}
    pool = [r for r in val if len(set(r[4]["title"]))==2 and clean(r[1]) not in used]
    pool.sort(key=lambda r:sha("LM06-v1|"+r[0]))
    old = json.loads((HERE.parent/"validation_questions.json").read_bytes())
    assert [r[0] for r in pool[:100]] == [x["id"] for x in old]
    used.update(clean(x["question"]) for x in old)
    ids = train_ids | {x["id"] for x in old}
    final = []
    skipped = 0
    for row in pool[100:]:
        if clean(row[1]) in used or row[0] in ids:
            skipped += 1
            continue
        final.append(row)
        ids.add(row[0])
        used.add(clean(row[1]))
        if len(final)==200:
            break
    assert len(final)==200
    previous = {clean(q["question"]) for q in json.loads((DATA/"questions.json").read_bytes())}
    binary = {"đúng":[], "không":[], "other":[]}
    for row in sorted(train,key=lambda r:sha("LM06-pilot|"+r[0])):
        if clean(row[1]) in previous or len(set(row[4]["title"]))!=2:
            continue
        previous.add(clean(row[1]))
        binary.get(clean(row[2]),binary["other"]).append(row)
    pilot = [r for j in range(5) for r in (binary["đúng"][j],binary["other"][2*j],
                                           binary["không"][j],binary["other"][2*j+1])]
    for name, rows in [("pilot",pilot),("validation200",final)]:
        questions, refs = export(rows)
        ordered = [q["id"] for q in questions]
        manifest = dict(split="train" if name=="pilot" else "validation",
                        n=len(rows), ids_sha256=sha("\n".join(ordered)),
                        questions_sha256=sha(json.dumps(questions,ensure_ascii=False,sort_keys=True)),
                        n_binary=sum(clean(r[2]) in ("đúng","không") for r in rows),
                        ids=ordered)
        if name=="validation200":
            manifest["skipped"]=skipped
        print({k:v for k,v in manifest.items() if k!="ids"})
        save(name+"_manifest.json",manifest)
        save(name+"_questions.json",questions)
        save(name+"_references.json",refs)


if __name__=="__main__":
    main()

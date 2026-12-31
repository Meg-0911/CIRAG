"""Build Retrieval and Order Diagnostics validation notebook or score its downloaded JSON locally."""
import json
import random
import sys
from pathlib import Path
from statistics import mean
from benchmark.full import dataset
from benchmark.baseline.shared import rank_passages
from benchmark.v3 import embed
from benchmark.score import normalize,scores,ABSTAIN

HERE = Path(__file__).parent
MODES = ['original','reverse','random42','random123','oracle_text','oracle_triple']


def prepare():
    qs,refs = dataset('validation')
    tasks = []
    for q in random.Random(42).sample(sorted(qs,key=lambda q:q['id']),100):
        uid = q['id']
        docs = q['passages']
        ranked = [p['passage_index'] for p in rank_passages(q['question'],docs)]
        gold = {e['title'] for e in refs[uid]['evidence']}
        oracle = ranked[:4]
        for i in ranked[4:]:
            if docs[i]['title'] in gold:
                j = max(j for j,k in enumerate(oracle) if docs[k]['title'] not in gold)
                oracle[j] = i
        oracle.sort(key=ranked.index)
        assert gold <= {docs[k]['title'] for k in oracle}
        a = ranked[:4]
        orders = [a,a[::-1]]+[random.Random(str(seed)+uid).sample(a,4) for seed in (42,123)]
        tasks.append(dict(**q,orders=orders+[oracle,oracle]))
    return tasks,refs


RUN = '''
import zipfile
model = QwenGenerator()
'''
LOOP = '''
path = Path("validation_diagnostic_predictions.json")
rows = json.loads(path.read_bytes()) if path.exists() else {}
for q in tasks:
    uid = q['id']
    if uid in rows:
        continue
    answers = []
    for j,order in enumerate(q['orders']):
        passages = [q['passages'][i] for i in order]
        if j<5:
            answer = model.generate(baseline_prompt(q['question'], passages))
        else:
            answer = fixed_infer(dict(q,passages=passages), model)[0]['prediction']
        assert answer.strip()
        answers.append(answer)
    rows[uid] = answers
    tmp = path.with_suffix('.tmp')
    tmp.write_text(json.dumps(rows,ensure_ascii=False),encoding='utf8')
    tmp.replace(path)
    print(len(rows),uid)
assert len(rows)==100
if 'google.colab' in sys.modules:
    from google.colab import files
    files.download(str(path))
'''


def build(tasks):
    doc = json.loads((HERE.parent/'benchmark/LM06_VIMQA.ipynb').read_bytes())
    c = doc['cells']
    infer = ''.join(c[6]['source']).split('    triples = ',1)[1]
    fixed = '''def fixed_infer(q, model):
    model.synchronize()
    start = time.perf_counter()
    question = q["question"]
    titles = [p["title"] for p in q["passages"]]
    rejected = []
    facts = [f for p in q["passages"] for f in extract_triples(model,p,rejected)]
    history = []
    if facts:
        try:
            history,_ = integrate(model,question,question,[],facts)
        except IntegrationFormatError:
            pass
    steps = [dict(next_query="")]
    triples = ''' + infer
    cells = [dict(cell_type='markdown',metadata={},source=['# Retrieval and Order Diagnostics · 100 câu validation · Colab GPU\n',
             'Oracle dùng tiêu đề chuẩn khi chuẩn bị dữ liệu. Không dùng để xếp hạng hệ thống. ',
             'Chạy tất cả. Nếu gián đoạn, tải validation_diagnostic_predictions.json lên thư mục làm việc trước khi chạy tiếp.'])]
    for s in [''.join(c[i]['source']) for i in (1,3,5)] + [fixed,embed(tasks),RUN,LOOP]:
        compile(s,'gpu','exec')
        cells.append(dict(cell_type='code',metadata={},execution_count=None,outputs=[],source=s.splitlines(True)))
    doc.update(cells=cells,metadata={'accelerator':'GPU'},nbformat_minor=4)
    (HERE/'retrieval_and_order_diagnostics.ipynb').write_text(json.dumps(doc,ensure_ascii=False),encoding='utf8')


def evaluate(tasks,refs,rows):
    assert set(rows)=={q['id'] for q in tasks} and all(len(r)==6 for r in rows.values())
    for j,name in enumerate(MODES):
        pairs = [scores(r[j],refs[k]['answer']) for k,r in rows.items()]
        print(name,dict(em=mean(x for x,y in pairs),f1=mean(y for x,y in pairs),
                        abstain=mean(normalize(r[j])==ABSTAIN for r in rows.values()),
                        change_vs_original=mean(normalize(r[j])!=normalize(r[0]) for r in rows.values())))


if __name__=='__main__':
    tasks,refs = prepare()
    if len(sys.argv)==1:
        build(tasks)
    else:
        evaluate(tasks,refs,json.loads(Path(sys.argv[1]).read_bytes()))

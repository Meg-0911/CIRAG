"""Post-hoc paired diagnostics. Run python -m experiments.replay."""
import json
from collections import Counter
from zipfile import ZipFile
import numpy as np
from benchmark.score import scores, normalize, ABSTAIN, BINARY
from benchmark.full import dataset
from experiments.diagnostics import ROOT, save

_, refs = dataset('test')
data = []
for path in sorted(ROOT.glob('lm06_test_*.zip')):
    with ZipFile(path) as z:
        rows = json.loads(z.read('rows.json'))
    for r in rows:
        uid = r['id']
        gold = refs[uid]['answer']
        ev = {(e['title'],e['sent_id']) for e in refs[uid]['evidence']}
        steps = r['trace']['steps']
        selected = [x for s in steps for x in s['selected']]
        def hit(answer):
            return scores(answer,gold)[0]
        def stage():
            if not {t for t,i in ev} <= set(r['v1']['retrieved_titles']):
                return 'title'
            for key in ('candidates','selected'):
                if not ev <= {(x['title'],x['sent_id']) for s in steps for x in s[key]}:
                    return key
            return 'retained'
        v,c = (r[k]['prediction'] for k in ('v1','control'))
        a = r.get('conditional',r)
        base = a['baseline']['prediction']
        retry = normalize(base)==ABSTAIN
        eligible = retry and set(a['v1']['retrieved_titles'])<=set(a['baseline']['retrieved_titles'])
        def replay(key):
            return a[key]['prediction'] if eligible else base
        item = dict(id=uid,binary=int(normalize(gold) in BINARY),diff=hit(v)-hit(c),
                    refusal=int(normalize(v)==ABSTAIN),empty=int(not selected),stage=stage(),
                    retry=int(retry),eligible=int(eligible))
        for key in ('control','v1','v2','v3'):
            answer = replay(key)
            item[key] = hit(answer)
            item[key+'_wrong'] = int(not hit(answer) and normalize(answer)!=ABSTAIN)
        data.append(item)
        if item['diff']==1 and not item['binary'] and len(selected)<=2:
            print(uid,r['trace']['question'],v,c,[(x['subject'],x['relation'],x['object']) for x in selected])
assert len(data)==len(set(x['id'] for x in data))==1003
save('replay',data)
for d in (1,-1):
    print(d,Counter((x['binary'],x['stage']) for x in data if x['diff']==d))
print('refusals',Counter((x['empty'],x['stage']) for x in data if x['refusal']))
for k in ('control','v1','v2','v3'):
    print(k,sum(x[k] for x in data),sum(x[k+'_wrong'] for x in data if x['retry']))
diff = np.array([x['v3']-x['control'] for x in data])
rng = np.random.default_rng(42)
print(Counter(diff),np.percentile([rng.choice(diff,len(diff)).mean()*100 for _ in range(10000)],[2.5,97.5]))

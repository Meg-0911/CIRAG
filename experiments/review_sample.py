import json,csv,random
from pathlib import Path
from benchmark.full import dataset
qs,refs=dataset('test')
qs={x['id']:x['question'] for x in qs}
d=json.loads(Path('benchmark/results/test1003/test_scores.json').read_bytes())['cases']['hybrid']
ids=random.Random(42).sample(sorted(i for i,x in d.items() if not x['abstain'] and not x['em']),30)
with (Path(__file__).resolve().parents[1]/'annotation/annotations.csv').open(encoding='utf-8-sig') as f:
    lookup={r['id']:[r['label_1'],r['label_2']] for r in csv.DictReader(f)}
assert set(ids)==set(lookup)
from collections import Counter
a,b=map(Counter,zip(*lookup.values()))
n=len(ids)
m=sum(x==y for x,y in lookup.values())
e=sum(a[k]*b[k] for k in a)
print(a,b,m/n,(n*m-e)/(n*n-e))
with Path(__file__).with_name('review_sample.csv').open('w',encoding='utf-8-sig',newline='') as f:
    w=csv.writer(f)
    w.writerow(['id','question','reference','prediction','label_1','label_2'])
    for i in ids:w.writerow([i,qs[i],refs[i]['answer'],d[i]['prediction'],*lookup[i]])

"""Recompute exploratory suffix overrides and order retries using saved outputs."""
from pathlib import Path
from collections import Counter
import csv,json
import numpy as np
from experiments.gpu import prepare, normalize, scores, ABSTAIN
root=Path(__file__).resolve().parent
d=json.loads((root.parent/'benchmark/results/test1003/test_scores.json').read_bytes())['cases']
with (root/'phase_a/audit.csv').open(encoding='utf-8-sig') as f:
    rows=list(csv.DictReader(f))
assert len(rows)==1003 and set(x['id'] for x in rows)==set(d['hybrid'])
def col(k,m='em'):
    return np.array([d[k][x['id']][m] for x in rows])
def ci(delta):
    samples=np.random.default_rng(42).choice(delta,(10000,len(delta)))
    return np.round([100*delta.mean(),*np.percentile(100*samples.mean(1),[2.5,97.5])],2)
print('Matched - T',ci(col('control')-col('v1')))
flag=np.array([x['ending']=='True' for x in rows])
labels=np.array([x['label'] for x in rows])
print(Counter(labels[flag].tolist()))
for k in ['baseline','hybrid']:
    em,f1=[np.where(flag,labels=='đúng',col(k,m)) for m in ['em','f1']]
    print(k,em.sum(),round(em.mean()*100,2),round(f1.mean()*100,2),ci(em-col('hybrid')))
for label in sorted(set(labels)):
    print(label,[int(col(k)[labels==label].sum()) for k in ['baseline','conditional_baseline','hybrid']])
_,refs=prepare()
v=json.loads((root/'validation_diagnostic_predictions.json').read_bytes())
for j in range(1,4):
    print(j,Counter('skip' if normalize(x[j])==ABSTAIN else scores(x[j],refs[i]['answer'])[0] for i,x in v.items() if normalize(x[0])==ABSTAIN))

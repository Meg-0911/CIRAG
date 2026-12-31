"""Post-hoc analysis on test, using the Phase A audit and official scores."""
import csv,json
from pathlib import Path
import numpy as np
from benchmark.full import dataset
from benchmark.score import normalize

root=Path(__file__).resolve().parent
out=root/'phase_c'
out.mkdir(exist_ok=True)
def save(name,rows):
    with (out/(name+'.csv')).open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,rows[0])
        w.writeheader()
        w.writerows(rows)
with (root/'phase_a/audit.csv').open(encoding='utf-8-sig') as f:
    rows=list(csv.DictReader(f))
qs,refs=dataset('test')
questions={q['id']:q['question'] for q in qs}
cases=json.loads((root.parent/'benchmark/results/test1003/test_scores.json').read_bytes())['cases']
assert len(rows)==1003 and {r['id'] for r in rows}==refs.keys()
def col(k):
    return np.array([int(r[k]) for r in rows])
mask=np.array([r['retry']=='True' for r in rows])
assert mask.sum()==223
def ci(v):
    rng=np.random.default_rng(42)
    lo,hi=np.percentile(rng.choice(v,(10000,len(v))).mean(1)*100,[2.5,97.5])
    return dict(n=len(v),points=round(v.mean()*100,4),low=round(lo,4),high=round(hi,4))
base=col('conditional_baseline')
policies={'BM25':col('baseline'),'conditional':base}
for title,k in zip(['P','TP','TSP'],['control','v2','v3']):
    policies[title]=np.where(mask,col('retry_'+k),base)
assert np.array_equal(policies['TSP'],col('hybrid'))
ablation=[]
prev=None
for k,x in policies.items():
    d=(x==1).astype(int)
    ablation.append(dict(policy=k,correct=d.sum(),wrong=(x==-1).sum(),abstain=(x==0).sum(),em=d.mean()*100,
                         net=(d-prev).sum() if prev is not None else '',**ci(d-prev if prev is not None else d)))
    prev=d
save('ablation',ablation)
t,p=col('retry_v1')==1,col('retry_control')==1
save('overlap',[dict(group=k,count=v[mask].sum(),**ci(v[mask])) for k,v in
                [('T_only',t&~p),('P_only',p&~t),('both',p&t),('neither',~(p|t)),('T_minus_P',t.astype(int)-p)]])
utility=[]
for a,b in [('TSP','conditional'),('TP','P'),('TSP','TP'),('TSP','P')]:
    x,y=policies[a],policies[b]
    c=(x==1).astype(int)-(y==1)
    w=(x==-1).astype(int)-(y==-1)
    for subset in [mask,np.ones(len(mask),bool)]:
        for cost in [0,.25,.5,1]:
            utility.append(dict(a=a,b=b,net_correct=c.sum(),net_wrong=w.sum(),threshold=c.sum()/w.sum(),
                                penalty=cost,**ci((c-cost*w)[subset])))
save('utility',utility)
groups=[]
examples=[]
for label in sorted({r['label'] for r in rows}):
    m=mask & np.array([r['label']==label for r in rows])
    groups.append(dict(label=label,n=m.sum(),T_only=(m&t&~p).sum(),P_only=(m&p&~t).sum(),both=(m&t&p).sum(),
                       TP_minus_P=((policies['TP']==1).astype(int)-p)[m].sum()))
for i,r in enumerate(rows):
    if mask[i] and (t[i] or p[i]):
        uid=r['id']
        examples.append(dict(id=uid,question=questions[uid],answer=refs[uid]['answer'],label=r['label'],
                             T=int(col('retry_v1')[i]),P=int(col('retry_control')[i]),TP=int(policies['TP'][i])))
save('by_reference',groups)
save('examples',examples)
words='không một hai ba bốn năm sáu bảy tám chín mười'.split()
# Only standalone positive integers 1..10; avoid mapping binary "không" to zero.
numbers={v:str(i) for i,v in enumerate(words) if i}
def canon(s):
    s=normalize(s)
    return numbers.get(s,s)
changes=[]
summary=[]
for k,table in cases.items():
    before=sum(v['em'] for v in table.values())
    added=0
    for uid,v in table.items():
        g=refs[uid]['answer']
        if not v['em'] and canon(g)==canon(v['prediction']):
            changes.append(dict(method=k,id=uid,question=questions[uid],gold=g,prediction=v['prediction']))
            added+=1
    summary.append(dict(method=k,correct=before,added=added,adjusted_em=100*(before+added)/len(table)))
save('numbers',summary)
if changes: save('number_examples',changes)
print(groups,summary)

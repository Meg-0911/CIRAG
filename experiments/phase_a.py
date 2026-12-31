"""Run from repository root: python -m experiments.phase_a"""
from pathlib import Path
from zipfile import ZipFile
import csv, json
import numpy as np
from benchmark.full import dataset, replay_four, is_confirmation
from benchmark.score import normalize, scores, ABSTAIN, BINARY

root = Path(__file__).resolve().parent
out = root/'phase_a'
out.mkdir(exist_ok=True)
def save(name, rows):
    with (out/(name+'.csv')).open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,rows[0])
        w.writeheader()
        w.writerows(rows)

def interval(x):
    x=np.asarray(x,float)
    rng=np.random.default_rng(42)
    draws=np.concatenate([rng.choice(x,(100,len(x))).mean(1) for _ in range(100)])
    return dict(n=len(x),estimate=x.mean(),low=np.quantile(draws,.025),high=np.quantile(draws,.975))

folder=root.parent/'benchmark/results/test1003'
cases=json.loads((folder/'test_scores.json').read_bytes())['cases']
questions,refs=dataset('test')
raw={}
for path in sorted(folder.glob('lm06_test_*.zip')):
    with ZipFile(path) as z:
        for row in json.loads(z.read('rows.json')):
            assert row['id'] not in raw
            raw[row['id']]=row
assert raw.keys()==refs.keys() and len(raw)==1003
with (root/'replay.csv').open(encoding='utf-8-sig') as f:
    old={r['id']:r for r in csv.DictReader(f)}
records=[]
for q in questions:
    uid=q['id']
    r=raw[uid]
    a=r.get('conditional',r)
    base=a['baseline']
    g=normalize(refs[uid]['answer'])
    ev={(x['title'],x['sent_id']) for x in refs[uid]['evidence']}
    src={(x['title'],x['sent_id']) for s in r['trace']['steps'] for x in s['selected']}
    rec=dict(id=uid,label=g if g in BINARY else 'other',ending=is_confirmation(q['question']),
             retained=ev<=src,retry=normalize(base['prediction'])==ABSTAIN)
    assert rec['retained']==(old[uid]['stage']=='retained')
    for m,table in cases.items():
        obj=base if m=='conditional_baseline' else replay_four(a) if m=='hybrid' else r[m]
        pred=obj['prediction']
        hit,f1=scores(pred,refs[uid]['answer'])
        ans=normalize(pred)
        assert (pred,hit,f1,int(ans==ABSTAIN))==tuple(table[uid][k] for k in ('prediction','em','f1','abstain'))
        rec[m]=hit if hit or ans==ABSTAIN else -1
        rec[m+'_class']=ans if ans in BINARY else 'abstain' if ans==ABSTAIN else 'other'
    for k in ['control','v1','v2','v3']:
        value=0
        if rec['retry'] and set(a[k]['retrieved_titles'])<=set(base['retrieved_titles']):
            pred=a[k]['prediction']
            value=0 if normalize(pred)==ABSTAIN else 2*scores(pred,refs[uid]['answer'])[0]-1
        rec['retry_'+k]=value
        assert (value if rec['retry'] else rec['conditional_baseline'])==int(old[uid][k])-int(old[uid][k+'_wrong'])
    rec['only_T']=int(rec['v1']==1 and rec['control']!=1)
    records.append(rec)
save('audit',records)
def col(k,rows=records):
    return np.array([r[k] for r in rows])
utilities=[]
ci=[]
retry=[r for r in records if r['retry']]
assert len(retry)==223
for group,rows,methods in [('all',records,list(cases)),('retry',retry,['retry_'+k for k in ('control','v1','v2','v3')])]:
    for m in methods+['always_abstain']:
        x=col(m,rows) if m!='always_abstain' else np.zeros(len(rows))
        c,w=int(sum(x==1)),int(sum(x==-1))
        utilities.append(dict(group=group,method=m,correct=c,wrong=w,abstain=len(x)-c-w,
                              **{f'u_{l}':(c-l*w)/len(x) for l in [0,.25,.5,1]}))
save('utility',utilities)
for a,b,rows in [('hybrid','conditional_baseline',records),('retry_v1','retry_control',retry),
                 ('retry_v3','retry_v2',retry),('retry_v2','retry_v1',retry)]:
    for l in [0,.25,.5,1]:
        def u(k):
            x=col(k,rows)
            return np.where(x<0,-l,x)
        ci.append(dict(metric=f'U({l}) {a} minus {b}',**interval(u(a)-u(b))))
matrix=[]
sub=[]
for m in list(cases)+['always_yes']:
    rates=[]
    for label in ['đúng','không']:
        predictions=[x[m+'_class'] if m!='always_yes' else 'đúng' for x in records if x['label']==label]
        rates.append(predictions.count(label)/len(predictions))
        matrix.append(dict(method=m,label=label,n=len(predictions),**{k:predictions.count(k) for k in ('đúng','không','abstain','other')}))
    for row in matrix[-2:]:
        row['balanced_accuracy']=sum(rates)/2
    if m=='always_yes':continue
    for flag in [True,False]:
        rows=[r for r in records if r['ending']==flag]
        x=col(m,rows)
        sub.append(dict(method=m,confirmation=flag,n=len(x),binary=sum(r['label']!='other' for r in rows),
                        correct=sum(x==1),abstain=sum(x==0),em=np.mean(x==1)))
save('confusion',matrix)
save('ending',sub)
for flag in [True,False]:
    rows=[r for r in records if r['ending']==flag]
    ci.append(dict(metric=f'Hybrid minus BM25 EM confirmation={flag}',**interval((col('hybrid',rows)==1)*1.-(col('baseline',rows)==1))))
    ci.append(dict(metric=f'T only retained={flag}',**interval(col('only_T')[col('retained')==flag])))
qs,vr=dataset('validation')
val=json.loads((root/'validation_diagnostic_predictions.json').read_bytes())
v=np.array([[scores(p,vr[k]['answer'])[0] for p in ps] for k,ps in val.items()])
assert v.shape==(100,6)
for j,k,m in [(1,0,'reverse'),(2,0,'random42'),(3,0,'random123'),(4,0,'oracle text'),(5,4,'oracle triple vs oracle text')]:
    ci.append(dict(metric='validation EM delta '+m,**interval(v[:,j]-v[:,k])))
def stratified(name, groups, weights):
    rng=np.random.default_rng(42)
    draws=np.zeros(10000)
    for x,w in zip(groups,weights):
        draws+=w*rng.choice(x,(10000,len(x))).mean(1)
    ci.append(dict(metric=name,n=sum(map(len,groups)),estimate=sum(w*x.mean() for x,w in zip(groups,weights)),
                   low=np.quantile(draws,.025),high=np.quantile(draws,.975)))

stratified('T only retained minus missing',
           [col('only_T')[col('retained')==v] for v in (True,False)],[1,-1])
stratified('Hybrid balanced accuracy',
           [(col('hybrid')[col('label')==v]==1) for v in ('đúng','không')],[.5,.5])
save('bootstrap',ci)
print('Verified',len(records)*len(cases),'predictions and',len(retry),'retry cases')

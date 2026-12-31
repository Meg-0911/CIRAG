from experiments.gpu import *
from collections import Counter
tasks,refs=prepare()
rows=json.loads((HERE/'validation_diagnostic_predictions.json').read_bytes())
assert len(rows)==100 and set(rows)=={t['id'] for t in tasks}
assert all(len(r)==6 and all(a.strip() for a in r) for r in rows.values())
out={}
for j,mode in enumerate(MODES):
    b=4 if j==5 else 0
    results=[scores(r[j],refs[k]['answer']) for k,r in rows.items()]
    delta=Counter(hit-scores(rows[k][b],refs[k]['answer'])[0] for k,(hit,_) in zip(rows,results))
    out[mode]=dict(em=sum(x for x,y in results),f1=round(sum(y for x,y in results),3),
        abstain=sum(normalize(r[j])==ABSTAIN for r in rows.values()),
        reference=MODES[b],wins=delta[1],losses=delta[-1],
        changed=sum(normalize(r[j])!=normalize(r[b]) for r in rows.values()))
out['any_order_change']=sum(len(set(map(normalize,r[:4])))>1 for r in rows.values())
out['any_em_change']=sum(len({scores(a,refs[k]['answer'])[0] for a in r[:4]})>1 for k,r in rows.items())
out['oracle_replaced']=sum(t['orders'][0]!=t['orders'][4] for t in tasks)
print(out)
(HERE/'validation_diagnostic_scores.json').write_text(json.dumps(out,indent=2))

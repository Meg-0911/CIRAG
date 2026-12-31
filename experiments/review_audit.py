"""Recount paired outcomes from existing logs. No inference or file updates."""
from collections import Counter
from pathlib import Path
import json
from experiments.gpu import prepare, normalize, scores, ABSTAIN
from benchmark.full import dataset, is_confirmation
root=Path(__file__).resolve().parent
def read(name):
    return json.loads((root/name).read_bytes())
systems=read('../benchmark/results/test1003/test_scores.json')['cases']
test,_=dataset('test')
def status(x):
    return 'skip' if x['abstain'] else 'hit' if x['em'] else 'miss'
print('TP to TSP',sorted(Counter((status(x),status(systems['v3'][i])) for i,x in systems['v2'].items()).items()))
def totals(ids,keys):
    return [len(ids)]+[sum(systems[k][i]['em'] for i in ids) for k in keys]
for ending in (True,False):
    ids=[q['id'] for q in test if is_confirmation(q['question'])==ending]
    print('confirmation, n/BM25/conditional/hybrid',ending,totals(ids,['baseline','conditional_baseline','hybrid']))
for pair in [(1,1),(1,0),(0,1),(0,0)]:
    ids=[i for i,x in systems['baseline'].items() if (x['both'],systems['control'][i]['both'])==pair]
    print('coverage, n/BM25/matched',pair,totals(ids,['baseline','control']))
tasks,refs=prepare()
v=read('validation_diagnostic_predictions.json')
b=read('phase_B_results.json')['runs']['B2']['rows']
assert set(v)==set(b)=={x['id'] for x in tasks}
def hit(i,a):
    return scores(a,refs[i]['answer'])[0]
a={i for i,r in v.items() if len(set(map(normalize,r[:4])))>1}
e={i for i,r in v.items() if len({hit(i,x) for x in r[:4]})>1}
o={x['id'] for x in tasks if x['orders'][0]!=x['orders'][4]}
print('answer/EM/oracle/overlap',len(a),len(e),len(o),len(e&o))
for k,j in [('text',4),('triple',5)]:
    print(k,'FP16/NF4 EM',sorted(Counter((hit(i,x[j]),hit(i,b[i][k])) for i,x in v.items()).items()))
    print('abstentions',[sum(normalize(x)==ABSTAIN for x in col) for col in [[x[j] for x in v.values()],[x[k] for x in b.values()]]])

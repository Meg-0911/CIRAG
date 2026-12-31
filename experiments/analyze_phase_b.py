from experiments.phase_b import *
from collections import Counter
tasks,refs=sample()
d=json.loads((HERE/'phase_B_results.json').read_bytes())
evaluate(tasks,refs,d)
ids=[q['id'] for q in tasks[:100]]
results={}
def test(x):
    return [round(float(t),3) for t in [x.sum(),*np.percentile(np.random.default_rng(42).choice(x,(10000,100)).sum(1),[2.5,97.5])]]
all_em={}
for tag,b in d['runs'].items():
    assert set(ids)==set(b['rows'])
    rows=[b['rows'][i] for i in ids]
    for r in rows:
        skip=normalize(r['triple'])==ABSTAIN
        assert skip==(r['verdict']=='SKIP')
        assert r['ordinary_fallback']==r['text' if skip else 'triple']
        assert r['verified_fallback']==r['triple' if r['verdict']=='YES' else 'text']
    stats=results[tag]={}
    em=all_em[tag]={}
    for k in ['text','triple','verified','ordinary_fallback','verified_fallback']:
        a=np.array([scores(r[k],refs[i]['answer']) for r,i in zip(rows,ids)])
        em[k]=a[:,0]
        stats[k]=dict(em=int(a[:,0].sum()),f1=round(a[:,1].sum(),3),abstain=sum(normalize(r[k])==ABSTAIN for r in rows))
    stats['details']=dict(verdict=Counter(r['verdict'] for r in rows),empty=sum(not r['selected'] for r in rows),rejected_correct=sum(int(v) for r,v in zip(rows,em['triple']) if r['verdict']=='NO'),text_minus_triple=test(em['text']-em['triple']),verification_delta=test(em['verified_fallback']-em['ordinary_fallback']),verified_vs_text=test(em['verified_fallback']-em['text']))
    print(tag,stats['details'])
results['7B_minus_3B']={k:test(all_em['B1'][k]-all_em['B2'][k]) for k in all_em['B1']}
results['7B_minus_3B']['gap']=test((all_em['B1']['text']-all_em['B1']['triple'])-(all_em['B2']['text']-all_em['B2']['triple']))
print(results['7B_minus_3B'])
results['units']='Percent. Contrast arrays: delta EM in points, 95% paired bootstrap lower and upper, 10000 resamples, seed 42.'
(HERE/'phase_B_scores.json').write_text(json.dumps(results,indent=2),encoding='utf8')

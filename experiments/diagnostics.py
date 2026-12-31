"""E1–E4. Run from project root with python -m experiments.diagnostics."""
import csv
import json
import random
from pathlib import Path
from statistics import mean
from zipfile import ZipFile
from benchmark.full import dataset, is_confirmation, title_order
from benchmark.baseline.shared import rank_passages
from benchmark.score import normalize, BINARY, scores

OUT = Path(__file__).parent
ROOT = OUT.parent/'benchmark/results/test1003'


def save(name, rows):
    with (OUT/(name+'.csv')).open('w',encoding='utf-8-sig',newline='') as f:
        writer = csv.DictWriter(f,rows[0])
        writer.writeheader()
        writer.writerows(rows)


def main():
    qs,refs = dataset('test')
    cases = json.loads((ROOT/'test_scores.json').read_bytes())['cases']
    traces = {}
    for file in sorted(ROOT.glob('lm06_test_*.zip')):
        with ZipFile(file) as z:
            for r in json.loads(z.read('rows.json')):
                assert r['id'] not in traces
                traces[r['id']] = r['trace']
    assert traces.keys()==refs.keys()
    groups = {}
    errors = []
    order = []
    for q in qs:
        uid = q['id']
        gold = refs[uid]
        label = normalize(gold['answer'])
        evidence = {(x['title'],x['sent_id']) for x in gold['evidence']}
        titles = {t for t,_ in evidence}
        a = [p['title'] for p in rank_passages(q['question'],q['passages'])]
        b = title_order(q['question'],a) if is_confirmation(q['question']) else a
        if set(a[:4])==set(b[:4]) and a[:4]!=b[:4]:
            l,r = (cases[m][uid] for m in ('baseline','conditional_baseline'))
            order.append(dict(id=uid,original=l['em'],promoted=r['em'],
                              flip=int(normalize(l['prediction'])!=normalize(r['prediction']))))
        for group in ('all',label if label in BINARY else 'other',f'{len(titles)}_titles',
                      'confirmation' if is_confirmation(q['question']) else 'other_ending'):
            groups.setdefault(group,[]).append(uid)
        for method,table in cases.items():
            item = table[uid]
            assert scores(item['prediction'],gold['answer'])[0]==item['em']
        v = cases['v1'][uid]
        if v['em'] or not cases['control'][uid]['em']:
            continue
        steps = traces[uid]['steps']
        def sources(key):
            return {(x['title'],x['sent_id']) for s in steps for x in s[key]}
        candidates,selected = sources('candidates'),sources('selected')
        assert selected <= candidates
        def literal(key):
            if label in BINARY:
                return ''
            return int(any(' '+label+' ' in ' '+normalize(' '.join(x[k] for k in ('subject','relation','object')))+' '
                           for step in steps for x in step[key]))
        stage = ('missing_title' if not v['both'] else
                 'missing_candidate_source' if not evidence <= candidates else
                 'missing_selected_source' if not evidence <= selected else 'all_sources_retained')
        errors.append(dict(id=uid,stage=stage,hops=len(steps),abstain=v['abstain'],
                           answer_in_candidates=literal('candidates'),answer_in_selected=literal('selected'),
                           no_selected=int(not selected),rejected=sum(len(s['rejected']) for s in steps),
                           integration_error=int(any(x.get('stage')=='integration' for s in steps for x in s['rejected']))))
    sample = random.Random(42).sample(sorted(r['id'] for r in errors),50)
    for r in errors:
        r['sample'] = sample.index(r['id'])+1 if r['id'] in sample else 0
    save('error_sources',errors)
    save('order_observed',order)
    review = []
    for i,uid in enumerate(sample,1):
        t = traces[uid]
        gold = refs[uid]
        def facts(key):
            return ' | '.join(f"{x['title']}[{x['sent_id']}] {x['subject']} / {x['relation']} / {x['object']}"
                              for step in t['steps'] for x in step[key])
        src = {x['title']:x['sentences'] for x in next(q for q in qs if q['id']==uid)['passages']}
        review.append(dict(sample=i,id=uid,question=t['question'],gold=gold['answer'],prediction=t['prediction'],
                           evidence=' | '.join(src[x['title']][x['sent_id']] for x in gold['evidence']),
                           candidates=facts('candidates'),selected=facts('selected')))
    save('review',review)
    rows = []
    for group,ids in groups.items():
        for method,table in cases.items():
            data = [table[i] for i in ids]
            subsets = {'any':data}
            if group=='all':
                subsets.update({str(b):[x for x in data if x['both']==b] for b in (0,1)})
            for covered,xs in subsets.items():
                avg = lambda key: round(mean(x[key] for x in xs),6)
                rows.append(dict(group=group,method=method,covered=covered,n=len(xs),
                                 correct=sum(x['em'] for x in xs),em=avg('em'),f1=avg('f1'),
                                 abstain=avg('abstain'),seconds=avg('seconds'),coverage=avg('both')))
    save('diagnostics',rows)


if __name__=='__main__':
    main()

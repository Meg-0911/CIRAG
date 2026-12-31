"""Build standalone Colab notebook or score its JSON export."""
import inspect,json,random,hashlib,sys
from pathlib import Path
from benchmark import full as f,score,v3
root=Path(__file__).resolve().parent
qs,refs=f.dataset('validation')
prior=set(json.loads((root/'validation_diagnostic_predictions.json').read_bytes()))
for run in json.loads((root/'phase_B_results.json').read_bytes())['runs'].values():
    prior.update(run['rows'])
ids=random.Random(2026).sample(sorted(set(f.remaining_validation(refs))-prior),100)
tasks=[next(q for q in qs if q['id']==i) for i in ids]
digest=score.sha(json.dumps(tasks,ensure_ascii=False,sort_keys=True))
def cells(path):
    return [''.join(c['source']) for c in json.loads(path.read_bytes())['cells']]
s=cells(f.ROOT/'LM06_VIMQA.ipynb')
d=cells(root/'retrieval_and_order_diagnostics.ipynb')
assert s[5]==d[3]
defs='\n'.join(inspect.getsource(fn) for fn in [score.normalize,v3.source_passages,f.is_confirmation,f.title_order,f.title_rank]).replace('score.normalize(','normalize(')
defs+='\nCONFIRM_ONLY=True\nABSTAIN='+repr(score.ABSTAIN)+'\n'
defs+=('def baseline('+s[8].split('def baseline(')[1].split('def run(')[0]).replace('rank_passages(','title_rank(')
defs+='\n'+s[6].replace('rank_passages(','title_rank(')
defs+='''
class OutsideBudget(Exception):
    pass
'''
defs+=s[6].replace('def infer(q, model):','def bounded(q, model, allowed):\n'+
    '    def limited_rank(*args,**kwargs):\n        docs=title_rank(*args,**kwargs)\n        if any(p["title"] not in allowed for p in docs): raise OutsideBudget\n        return docs').replace('rank_passages(','limited_rank(')
algorithm=r'''
HINT="Đọc mỗi bộ ba theo thứ tự chủ thể, quan hệ, đối tượng. Nối các bộ ba qua thực thể chung để xác định thuộc tính được hỏi. Chỉ dùng dữ kiện trong bộ ba. Nếu thiếu dữ kiện, trả lời không đủ thông tin.\n"
def abstains(x):
    return normalize(x)==ABSTAIN
def hybrid(q,m):
    m.synchronize()
    start=time.perf_counter()
    base,info=baseline(q,m)
    ans=base['prediction']
    record=dict(base=base,route=['base'])
    if abstains(ans):
        try:
            t,tr=bounded(q,m,set(base['retrieved_titles']))
        except OutsideBudget:
            record['route'].append('budget_stop')
        else:
            ans=t['prediction']
            record.update(triple=t,steps=tr['steps'])
            record['route'].append('T')
            if abstains(ans):
                docs=source_passages(q,tr['steps'])
                if docs:
                    ans=m.generate(baseline_prompt(q['question'],docs))
                    record['sentence']=ans
                    record['route'].append('S')
                if abstains(ans):
                    by_title={p['title']:p for p in q['passages']}
                    prompt=baseline_prompt(q['question'],[by_title[k] for k in t['retrieved_titles']])
                    ans=base['prediction'] if prompt==info['prompt'] else m.generate(prompt)
                    record['route'].append('P_reused' if prompt==info['prompt'] else 'P')
    m.synchronize()
    record.update(prediction=ans,seconds=time.perf_counter()-start)
    if not ans.strip(): raise ValueError(q['id'])
    return record

def prompts(q,m,r):
    # Reuse exact same trace only if the budget never cut retrieval short.
    if 'steps' in r:
        t,steps=r['triple'],r['steps']
    else:
        t,tr=infer(q,m)
        steps=tr['steps']
    triples=[[a['subject'],a['relation'],a['object']] for step in steps for a in step['selected']]
    prompt=f"NGỮ CẢNH (bộ ba): {dump(triples)}\nCÂU HỎI: {q['question']}\nĐÁP ÁN NGẮN:"
    alt=m.generate(HINT+prompt) if triples else ABSTAIN
    if not alt.strip(): raise ValueError(q['id'])
    return dict(original=t['prediction'],guided=alt,steps=steps,nonempty=bool(triples))
'''
protocol=hashlib.sha256((''.join(d[1:4])+defs+algorithm).encode()).hexdigest()
folder="""from pathlib import Path
import json,hashlib
if not Path('/content/drive/MyDrive').is_dir():
    from google.colab import drive
    drive.mount('/content/drive')
folder=Path('/content/drive/MyDrive/LM06_Phase_D')
folder.mkdir(parents=True,exist_ok=True)
path=folder/'phase_D_results.json'
print(path)
"""
run=folder+f"protocol={protocol!r}\n"+'''
import torch
if not torch.cuda.is_available(): raise RuntimeError('Bật T4 GPU và chạy lại từ đầu.')
data_hash=hashlib.sha256(raw).hexdigest()
state=json.loads(path.read_bytes()) if path.exists() else dict(protocol=protocol,data_hash=data_hash,rows={},sessions=[])
assert state['protocol']==protocol and state['data_hash']==data_hash
rows=state['rows']
def save():
    tmp=path.with_suffix('.tmp')
    tmp.write_text(json.dumps(state,ensure_ascii=False),encoding='utf8')
    tmp.replace(path)
if len(rows)<len(tasks) or any('prompts' not in r for r in rows.values()):
    model=QwenGenerator()
    assert model.revision==MODEL_REVISION
    model.generate("Câu hỏi: Một cộng một bằng bao nhiêu?")
    state['sessions'].append(dict(model=model.info,gpu=torch.cuda.get_device_name(),torch=str(torch.__version__),packages=packages,hint=HINT))
    for phase in ['hybrid','prompts']:
        for i,q in enumerate(tasks,1):
            r=rows.setdefault(q['id'],{})
            if phase in r: continue
            r[phase]=hybrid(q,model) if phase=='hybrid' else prompts(q,model,r['hybrid'])
            r[phase]['session']=len(state['sessions'])-1
            save()
            print(phase,i,'/',len(tasks),q['id'],flush=True)
print('Hoàn tất',len(rows),path)
'''
download=folder+"""from google.colab import files
result=json.loads(path.read_bytes())
print('Hybrid / prompt:',*[sum(k in r for r in result['rows'].values()) for k in ['hybrid','prompts']])
files.download(str(path))
"""
codes=[d[1],d[2],d[3],defs,algorithm,v3.embed(tasks),run,download]
def build():
    nb=dict(nbformat=4,nbformat_minor=4,metadata=dict(accelerator='GPU',kernelspec=dict(name='python3',display_name='Python 3')),cells=[])
    nb['cells'].append(dict(cell_type='markdown',metadata={},source=['# LM06 · Phase D · VIMQA validation\n',
        'Chọn T4 GPU trong phiên Colab mới, chạy tất cả và cấp quyền Drive. Sau khi ngắt phiên, chạy lại từ đầu. Ô cuối tải được cả khi không có GPU.\n',
        '100 câu validation (seed 2026), loại 300 ID phát triển và các ID đã chạy chẩn đoán A/B trên validation. Không dùng nhãn hay thứ tự oracle. Đây vẫn là validation.\n',
        'D1 đo Hybrid trực tiếp, đồng bộ CUDA, loại thời gian tải mô hình, khởi động và ghi Drive. Dừng trước khi trích đoạn ngoài top 4. D2 so prompt gốc và prompt hướng dẫn nối quan hệ trên cùng bộ ba, cho phép truy xuất hai lượt độc lập với giới hạn D1. Không cộng D2 vào thời gian D1.\n',
        'Dữ liệu [VIMQA](https://huggingface.co/datasets/nguyenlab/vimqa), [Qwen2.5-3B-Instruct](https://huggingface.co/Qwen/Qwen2.5-3B-Instruct), mã nguồn LM06.']))
    for code in codes:
        compile(code,'cell','exec')
        nb['cells'].append(dict(cell_type='code',metadata={},execution_count=None,outputs=[],source=code.splitlines(True)))
    (root/'LM06_Phase_D.ipynb').write_text(json.dumps(nb,ensure_ascii=False),encoding='utf8')
def evaluate(path):
    import numpy as np
    state=json.loads(Path(path).read_bytes())
    assert state['data_hash']==digest and state['protocol']==protocol and set(state['rows'])==set(ids)
    rows=[state['rows'][i] for i in ids]
    for r in rows:
        h=r['hybrid']
        assert set(h.get('triple',{}).get('retrieved_titles',[]))<=set(h['base']['retrieved_titles'])
    def metrics(pred):
        a=np.array([score.scores(x,refs[i]['answer']) for x,i in zip(pred,ids)])
        print('EM/F1',a.mean(0)*100,'abstain',sum(score.normalize(x)==score.ABSTAIN for x in pred))
        return a[:,0]
    for key,preds in [('D1',[ [r['hybrid']['base']['prediction'] for r in rows],[r['hybrid']['prediction'] for r in rows]]),
                      ('D2',[[r['prompts'][k] for r in rows] for k in ['original','guided']])]:
        print(key)
        a,b=map(metrics,preds)
        print('delta, CI',100*(b-a).mean(),np.percentile(np.random.default_rng(42).choice(b-a,(10000,100)).sum(1),[2.5,97.5]))
    print('nonempty',sum(r['prompts']['nonempty'] for r in rows))
    for j,session in enumerate(state['sessions']):
        times=[r['hybrid']['seconds'] for r in rows if r['hybrid']['session']==j]
        if times: print(session['gpu'],len(times),np.mean(times),np.median(times))
if __name__=='__main__':
    if len(sys.argv)>1: evaluate(sys.argv[1])
    else: build()
"""python -m experiments.phase_b [phase_B_results.json]"""
import json, sys, random
from pathlib import Path
from benchmark.full import dataset
from benchmark.baseline.shared import rank_passages
from benchmark.v3 import embed
from benchmark.score import scores, normalize, ABSTAIN
from experiments.gpu import prepare
import numpy as np

HERE=Path(__file__).parent

def sample():
    tasks,refs=prepare()
    prior=set(json.loads((HERE/'validation_diagnostic_predictions.json').read_bytes()))
    assert prior=={t['id'] for t in tasks}
    qs,_=dataset('validation')
    more=random.Random(314).sample(sorted([q for q in qs if q['id'] not in prior],key=lambda q:q['id']),100)
    for q in more:
        uid=q['id']
        gold={x['title'] for x in refs[uid]['evidence']}
        order=[p['passage_index'] for p in rank_passages(q['question'],q['passages'])]
        a=order[:4]
        oracle=a.copy()
        for i in order[4:]:
            if q['passages'][i]['title'] in gold:
                j=max(j for j,k in enumerate(oracle) if q['passages'][k]['title'] not in gold)
                oracle[j]=i
        oracle.sort(key=order.index)
        assert gold<={q['passages'][i]['title'] for i in oracle}
        tasks.append(dict(**q,orders=[a,a[::-1]]+[random.Random(str(seed)+uid).sample(a,4) for seed in (42,123)]+[oracle,oracle]))
    return tasks,refs

CONFIG="""# Chạy mặc định B1 + B2 + B3. Chỉ bật B4 khi còn quota.
RUN_B4 = False #@param {type:"boolean"}
DRIVE = True #@param {type:"boolean"}
"""
CHECKPOINT="""import json, hashlib
from pathlib import Path
RUN_B4 = globals().get('RUN_B4', False)
DRIVE = globals().get('DRIVE', True)
if DRIVE and not Path('/content/drive/MyDrive').is_dir():
    from google.colab import drive
    drive.mount('/content/drive')
folder=Path('/content/drive/MyDrive/LM06_Phase_B' if DRIVE else '/content')
folder.mkdir(parents=True, exist_ok=True)
path=folder/'phase_B_results.json'
print(path)
"""
GPU="""import torch
if not torch.cuda.is_available():
    raise RuntimeError('Chọn Runtime > Change runtime type > T4 GPU.')
print(torch.cuda.get_device_name())
"""

RUN='''
import gc
from transformers import BitsAndBytesConfig
from importlib.metadata import version
VERIFY = """Kiểm tra câu trả lời chỉ dựa trên các bộ ba. Chỉ chấp nhận nếu các bộ ba hỗ trợ đúng thực thể, quan hệ và thuộc tính cần hỏi, kể cả số lượng, thời gian, phủ định. Nếu thiếu mắt xích, trả về NO. Chỉ trả về YES hoặc NO."""
def solve(q,model,extra):
    def docs(i):
        return [q['passages'][k] for k in q['orders'][i]]
    def text(i):
        return model.generate(baseline_prompt(q['question'],docs(i)))
    result={'text':text(4)}
    ans,trace=fixed_infer(dict(q,passages=docs(4)),model)
    result.update(triple=ans['prediction'],selected=trace['selected'],rejected=len(trace['rejected']))
    if extra:
        for i,k in enumerate(['original','reverse','random42','random123']):
            result[k]=text(i)
    else:
        skip=result['triple'].strip().lower()=='không đủ thông tin'
        verdict='SKIP' if skip else model.generate(dump(dict(question=q['question'],triples=trace['selected'],answer=result['triple'])),VERIFY,12).strip().upper()
        result['verdict']=verdict
        result['verified']=result['triple'] if verdict=='YES' else 'không đủ thông tin'
        result['ordinary_fallback']=result['text'] if skip else result['triple']
        result['verified_fallback']=result['triple'] if verdict=='YES' else result['text']
    if any(isinstance(v,str) and not v.strip() for k,v in result.items() if k!='verdict'):
        raise ValueError(q['id'])
    return result

def save():
    tmp=path.with_suffix('.tmp')
    tmp.write_text(json.dumps(state,ensure_ascii=False),encoding='utf8')
    tmp.replace(path)

state=json.loads(path.read_bytes()) if path.exists() else dict(protocol=1,data_hash=hashlib.sha256(raw).hexdigest(),runs={})
assert state['protocol']==1 and state['data_hash']==hashlib.sha256(raw).hexdigest()
def run(tag,model_id,revision,extra):
    global MODEL_ID,quant
    MODEL_ID=model_id
    quant=None if extra else BitsAndBytesConfig(load_in_4bit=True,bnb_4bit_quant_type='nf4',bnb_4bit_compute_dtype=torch.float16)
    batch=tasks[100:] if extra else tasks[:100]
    block=state['runs'].setdefault(tag,dict(rows={}))
    rows=block['rows']
    assert set(rows)<={q['id'] for q in batch}
    if len(rows)==len(batch):
        print(tag,'đã đủ 100')
        return
    model=QwenGenerator(revision=block.get('revision',revision))
    block.update(revision=model.revision,info=model.info,gpu=torch.cuda.get_device_name(),torch=str(torch.__version__),
                 precision='FP16' if extra else 'NF4',versions={k:version(k) for k in packages})
    for q in batch:
        if q['id'] in rows: continue
        rows[q['id']]=solve(q,model,extra)
        save()
        print(tag,len(rows),'/100',q['id'],flush=True)
    del model

jobs=[('B1','Qwen/Qwen2.5-7B-Instruct','main',False),('B2','Qwen/Qwen2.5-3B-Instruct',MODEL_REVISION,False)]
if RUN_B4: jobs.append(('B4','Qwen/Qwen2.5-3B-Instruct',MODEL_REVISION,True))
for job in jobs:
    run(*job)
    gc.collect()
    torch.cuda.empty_cache()
print(path)
'''

def build(tasks):
    nb=json.loads((HERE/'retrieval_and_order_diagnostics.ipynb').read_bytes())
    src=[''.join(c['source']) for c in nb['cells']]
    setup=src[1].replace("packages = {","packages = {'bitsandbytes':'0.49.2',")
    model=src[2].replace('device_map="auto" if torch.cuda.is_available() else "cpu",','device_map={"":0}, **({"quantization_config":quant} if quant is not None else {}),')
    assert 'quantization_config' in model
    fixed=src[4].replace('return result, dict(id=', 'return result, dict(selected=triples,rejected=rejected,id=')
    nb['cells']=[dict(cell_type='markdown',metadata={},source=['# LM06 · Phase B · Colab T4\n',
        'Runtime → Change runtime type → T4 GPU. Run all trong phiên sạch. Cho phép Drive để giữ tiến độ sau mỗi ID. Nếu mất phiên, chạy lại với cùng cấu hình.\n',
        'B1 / B2 so 7B và 3B NF4 trên cùng 100 câu validation oracle. B3 kiểm tra thuộc tính trên cả hai. B4 tùy chọn chạy 100 câu khác với 3B FP16. Không có đáp án chuẩn trong đầu vào. Oracle dùng tiêu đề chú thích khi chuẩn bị dữ liệu.\n',
        'Nguồn: LM06, [VIMQA](https://huggingface.co/datasets/nguyenlab/vimqa), [Qwen](https://huggingface.co/Qwen), [CIRAG](https://aclanthology.org/2026.acl-long.1203/).'])]
    guard="""if not all(k in globals() for k in ('packages','QwenGenerator','integrate','fixed_infer','tasks','raw')):
    raise RuntimeError('Chạy các ô cài đặt, định nghĩa và dữ liệu phía trên trước khi chạy suy luận.')
"""
    for code in [CONFIG+GPU+CHECKPOINT,setup.replace('Chạy đầu tiên','Chạy sau ô cấu hình'),model,src[3],fixed,embed(tasks),GPU+CHECKPOINT+guard+RUN,
                 CHECKPOINT+"from google.colab import files\nif not path.is_file(): raise FileNotFoundError(path)\nfiles.download(str(path))"]:
        compile(code,'cell','exec')
        nb['cells'].append(dict(cell_type='code',metadata={},outputs=[],execution_count=None,source=code.splitlines(True)))
    (HERE/'LM06_Phase_B.ipynb').write_text(json.dumps(nb,ensure_ascii=False),encoding='utf8')

def evaluate(tasks,refs,state):
    import hashlib
    assert state['protocol']==1 and state['data_hash']==hashlib.sha256(json.dumps(tasks,ensure_ascii=False,sort_keys=True).encode()).hexdigest()
    gaps={}
    for tag,block in state['runs'].items():
        rows=block['rows']
        ids=[q['id'] for q in (tasks[100:] if tag=='B4' else tasks[:100])]
        if set(ids)!=set(rows):
            print(tag,len(rows),'incomplete')
            continue
        em={}
        for key in ['text','triple']+(['original','reverse','random42','random123'] if tag=='B4' else ['verified','ordinary_fallback','verified_fallback']):
            a=np.array([scores(rows[i][key],refs[i]['answer']) for i in ids])
            em[key]=a[:,0]
            print(tag,key,'EM/F1',a.mean(0)*100,'abstain',sum(normalize(rows[i][key])==ABSTAIN for i in ids))
        gaps[tag]=em['text']-em['triple']
        if tag!='B4':
            print('invalid verdicts',sum(r['verdict'] not in ['YES','NO','SKIP'] for r in rows.values()))
    if {'B1','B2'}<=gaps.keys():
        diff=gaps['B2']-gaps['B1']
        print('3B minus 7B gap (pp)',diff.sum(),'95% CI',np.percentile(np.random.default_rng(42).choice(diff,(10000,100)).sum(1),[2.5,97.5]))

if __name__=='__main__':
    tasks,refs=sample()
    if len(sys.argv)>1:
        evaluate(tasks,refs,json.loads(Path(sys.argv[1]).read_bytes()))
    else:
        build(tasks)

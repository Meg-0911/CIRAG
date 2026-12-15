"""Tạo hai notebook tự chứa, chỉ nhúng câu hỏi train."""
import base64
import gzip
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent

RUN = '''
import zipfile
from importlib.metadata import version

def text_control(q, titles, model):
    docs = {p["title"]:p for p in q["passages"]}
    model.synchronize()
    start = time.perf_counter()
    prompt = baseline_prompt(q["question"], [docs[t] for t in titles])
    answer = model.generate(prompt)
    model.synchronize()
    elapsed = time.perf_counter()-start
    if not answer.strip():
        raise ValueError("Đáp án rỗng")
    return dict(id=q["id"], prediction=answer, retrieved_titles=titles, elapsed_seconds=elapsed), prompt

def solve(q, model):
    if ROLE=="TV2":
        p,t = baseline(q, model)
        return dict(id=q["id"], baseline=p, trace=t)
    v1,t = infer(q, model)
    control,prompt = text_control(q,v1["retrieved_titles"],model)
    fallback = normalize(v1["prediction"])=="không đủ thông tin"
    v2 = dict(control if fallback else v1)
    v2["elapsed_seconds"] = v1["elapsed_seconds"] + (control["elapsed_seconds"] if fallback else 0)
    return dict(id=q["id"], v1=v1, control=control, v2=v2, fallback=fallback,
                trace=t, control_prompt=prompt)

def run(limit, model, config, path):
    rows = []
    if path.exists():
        with zipfile.ZipFile(path) as z:
            if json.loads(z.read("config.json"))!=config:
                raise ValueError("ZIP khác cấu hình")
            rows = json.loads(z.read("rows.json"))
        if [r["id"] for r in rows]!=[q["id"] for q in questions[:len(rows)]]:
            raise ValueError("Sai thứ tự ID")
    for q in questions[len(rows):limit]:
        rows.append(solve(q,model))
        tmp=path.with_suffix(".tmp")
        with zipfile.ZipFile(tmp,"w",zipfile.ZIP_DEFLATED) as z:
            for key,value in [("config",config),("rows",rows)]:
                z.writestr(key+".json",json.dumps(value,ensure_ascii=False,indent=2))
        tmp.replace(path)
        print(ROLE,len(rows),q["id"],flush=True)
    return rows
'''

def build(role):
    nb = json.loads((HERE.parent/"LM06_VIMQA.ipynb").read_bytes())
    src = ["".join(c["source"]) for c in nb["cells"]]
    nb["cells"]=[]
    def add(code,md=False):
        c=dict(cell_type="markdown" if md else "code",source=code.strip().splitlines(True),metadata={})
        if not md:
            compile(code.strip(),"validation200","exec")
            c.update(outputs=[],execution_count=None)
        nb["cells"].append(c)
    task = ("Kiểm tra BM25 top 4, prompt và đáp án baseline." if role=="TV2" else
            "Kiểm tra V1, văn bản cùng đoạn và nhánh thay đáp án khi V1 từ chối.")
    add(f"""# LM06 · {role} · 200 câu validation · hạn 17/12
{task} Mở notebook riêng tư trên Kaggle hoặc Colab, bật GPU miễn phí và Internet.
Chạy từ đầu, thử 3 rồi tiếp tục đến 100 và 200. Tải {role}_validation200.zip và lưu bản notebook đã chạy.
Nếu mất phiên, đưa ZIP cũ vào Kaggle Input hoặc thư mục hiện tại trên Colab rồi chạy lại.
Không cần tệp dữ liệu khác. Các bước dùng mã nhóm từ LM06_VIMQA.ipynb.
[VIMQA](https://huggingface.co/datasets/nguyenlab/vimqa) · [BM25](https://github.com/dorianbrown/rank_bm25) · [Qwen](https://huggingface.co/Qwen/Qwen2.5-3B-Instruct) · [CIRAG](https://aclanthology.org/2026.acl-long.1203/)""",True)
    guide=(HERE/"README.md").read_text(encoding="utf8")
    brief=guide.split("## "+role+" · ")[1].split("\n## ")[0]
    add("## "+brief.split("\n",1)[0]+"\n\n"+brief[brief.index("- **16/12**"):]+
        "\n## Cách chạy chung\n"+guide.split("## Cách chạy chung")[1].split("## Trưởng nhóm")[0],True)
    add("""import os,torch
if not torch.cuda.is_available():
    raise RuntimeError("Cần GPU miễn phí")
os.environ["HF_HUB_DISABLE_XET"]="1"
os.environ["HF_HUB_DOWNLOAD_TIMEOUT"]="120"
""")
    add(src[1])
    add(src[3])
    if role=="TV3":
        add(src[5])
        add(src[6])
    else:
        add("def baseline("+src[8].split("def baseline(")[1].split("def run(")[0])
    raw=(HERE/"validation200_questions.json").read_bytes()
    manifest=json.loads((HERE/"validation200_manifest.json").read_bytes())
    payload=base64.b64encode(gzip.compress(raw,mtime=0)).decode()
    add(f'''import base64,gzip
ROLE="{role}"
HASH="{manifest["questions_sha256"]}"
payload=(
'''+"\n".join(repr(payload[i:i+120]) for i in range(0,len(payload),120))+'''
)
questions=json.loads(gzip.decompress(base64.b64decode(payload)))
assert hashlib.sha256(json.dumps(questions,ensure_ascii=False,sort_keys=True).encode()).hexdigest()==HASH
assert len(questions)==200 and all(set(q)=={"id","question","passages"} for q in questions)
''')
    score=(HERE.parent/"score.py").read_text(encoding="utf8")
    add("def normalize("+score.split("def normalize(")[1].split("def scores(")[0]+RUN)
    add('''import shutil
archive=Path(ROLE+"_validation200.zip")
if not archive.exists() and Path("/kaggle/input").exists():
    files=list(Path("/kaggle/input").rglob(archive.name))
    if len(files)>1:
        raise ValueError("Chỉ đính kèm một ZIP cũ")
    if files:
        shutil.copyfile(files[0],archive)
model=QwenGenerator()
config=dict(role=ROLE, split="validation", questions_sha256=HASH, model=model.info,
            gpu=torch.cuda.get_device_name(),torch=str(torch.__version__),
            backend={p:version(p) for p in packages},bm25=dict(k1=1.5,b=.75,epsilon=.25))
if ROLE=="TV3":
    config.update(extract=EXTRACT,plan=PLAN,limits=[640,192,96])
print(config["gpu"],ROLE)
''')
    add("rows=run(3,model,config,archive)\nprint(rows[0])")
    add("rows=run(100,model,config,archive)\nprint(len(rows),archive.resolve())")
    add("rows=run(200,model,config,archive)\nassert len(rows)==200\nprint(archive.resolve())")
    add('''if "google.colab" in sys.modules:
    from google.colab import files
    files.download(str(archive))
else:
    from IPython.display import FileLink,display
    display(FileLink(str(archive)))''')
    add("## Ghi nhận khi kiểm tra\nĐiền các ID, quan sát và thay đổi kỹ thuật theo yêu cầu ở đầu notebook trước khi bàn giao.",True)
    (HERE/f"{role}_validation200.ipynb").write_text(json.dumps(nb,ensure_ascii=False,indent=1),encoding="utf8")

if __name__=="__main__":
    for role in ("TV2","TV3"):
        build(role)

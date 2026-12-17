"""Tạo gói benchmark final từ danh sách tệp cố định. Không gọi API hay GPU."""
import hashlib
import json
import sys
import tempfile
from pathlib import Path
from types import SimpleNamespace
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from benchmark import full

NAME = "LM06-VIMQA"
INPUT_HASH = "8c281892c817950e29e63585abafa26fce2c0ff223fb06e73bd748a7644320a8"
FILES = (
    "requirements.txt",
    "benchmark/__init__.py",
    "benchmark/baseline/__init__.py",
    "benchmark/baseline/shared.py",
    "benchmark/full.py",
    "benchmark/score.py",
    "benchmark/v3.py",
    "benchmark/reproduce.py",
    "benchmark/LM06_VIMQA.ipynb",
    "benchmark/results/test1003/test_scores.json",
    *(f"benchmark/results/test1003/lm06_test_{i:02d}.zip" for i in range(1, 12)),
    *(f"data/VIMQA/{split}.parquet" for split in ("train", "validation", "test")),
)


def notebooks(tmp):
    questions, _ = full.dataset("test")
    raw = json.dumps(questions, ensure_ascii=False, sort_keys=True)
    if hashlib.sha256(raw.encode()).hexdigest() != INPUT_HASH:
        raise ValueError("Test questions differ from the frozen input")
    for first in (1, 4, 7, 10):
        last = min(first + 2, 11)
        folder = tmp / str(first)
        args = SimpleNamespace(
            folder=folder, split="test", owner="local", first=first,
            v3=True, title_first=False, title_yesno=False,
            with_hybrid=True, cache_extract=False,
        )
        title = f"LM06 Full test {first:02d} {last:02d} Hybrid"
        full.make_notebook(args, questions[(first - 1) * 100:last * 100], title)
        path, = folder.glob("*.ipynb")
        yield f"notebooks/{path.name}", path


def package():
    target = ROOT / "dist" / f"{NAME}.zip"
    target.parent.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        files = {name: ROOT / name for name in FILES}
        files["README.md"] = ROOT / "tools/SUBMISSION.md"
        files.update(notebooks(Path(tmp)))
        checksums = []
        staging = target.with_suffix(".zip.tmp")
        with ZipFile(staging, "w") as archive:
            def put(name, data):
                info = ZipInfo(f"{NAME}/{name}", (2026, 12, 17, 0, 0, 0))
                info.external_attr = 0o100644 << 16
                archive.writestr(info, data, compress_type=ZIP_DEFLATED, compresslevel=6)

            for name, path in sorted(files.items()):
                data = path.read_bytes()
                put(name, data)
                checksums.append(f"{hashlib.sha256(data).hexdigest()}  {name}\n")
            put("SHA256SUMS", "".join(checksums).encode())
        with ZipFile(staging) as archive:
            if archive.testzip() is not None:
                raise ValueError("Corrupt ZIP")
        staging.replace(target)
    print(target)
    print(f"SHA-256  {hashlib.sha256(target.read_bytes()).hexdigest()}")


if __name__ == "__main__":
    package()

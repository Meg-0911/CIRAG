"""Chấm lại 11 lô test, in bảng và so sánh toàn bộ với kết quả đã lưu."""
import json
from pathlib import Path

if __package__:
    from . import full
else:
    import full


def main():
    root = Path(__file__).resolve().parent.parent
    manifest = root / "SHA256SUMS"
    if manifest.is_file():
        from hashlib import sha256
        for line in manifest.read_text(encoding="utf-8").splitlines():
            digest, name = line.split("  ", 1)
            if sha256((root / name).read_bytes()).hexdigest() != digest:
                raise ValueError(f"Checksum mismatch: {name}")

    folder = root / "benchmark/results/test1003"
    expected = json.loads((folder / "test_scores.json").read_bytes())
    result = full.evaluate("test", folder)
    if result != expected:
        raise ValueError("Recomputed scores differ from test_scores.json")
    print(f"{'System':<24} {'Correct':>7} {'EM (%)':>8} {'F1 (%)':>8}")
    for method, rows in result["cases"].items():
        metrics = result["summary"]["all"][method]
        hits = sum(row["em"] for row in rows.values())
        print(f"{method:<24} {hits:>7} {100*metrics['em']:>8.2f} {100*metrics['f1']:>8.2f}")
    print(f"Verified {len(result['cases'])} systems on {result['summary']['all']['n']} test questions.")


if __name__ == "__main__":
    main()

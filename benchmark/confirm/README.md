# VIMQA · Mẫu phát triển 200 câu

Thư mục này lưu thử nghiệm ngày 16–17/12. Mẫu gồm 108 câu nhị phân và 92 câu khác, ở vị trí 101–300 sau khi lọc và sắp thứ tự bằng mã băm. Xem [manifest](validation200_manifest.json) và [phân tích](../../docs/REPORT_ANALYSIS.md#3-quá-trình-thực-nghiệm). Để kiểm tra kết quả chính thức, dùng [hướng dẫn chấm 1.003 câu test](../../README.md).

| Notebook | Hệ được chạy | Đầu ra đã lưu |
| --- | --- | --- |
| [TV2](TV2_validation200.ipynb) | Baseline BM25 top 4 và Qwen | [ZIP baseline](../results/validation200/TV2_validation200.zip) |
| [TV3](TV3_validation200.ipynb) | V1, đối chứng dùng cùng đoạn và V2 | [ZIP ba hệ](../results/validation200/TV3_validation200.zip) |

## Đối chiếu kết quả

Chạy từ thư mục gốc, dùng Python 3.10 trở lên. Lệnh kiểm tra tập ID, cấu hình, prompt, thứ tự tài liệu, nguồn bộ ba, quy tắc từ chối và điểm số từng câu.

```powershell
$dir = "benchmark/results/validation200"
py -B -X utf8 benchmark/confirm/check_validation200.py "$dir/TV2_validation200.zip" "$dir/TV3_validation200.zip" --report "$dir/scores.json"
```

Hai ZIP đã được đóng gói lại từ JSON gốc. SHA-256 trong manifest TV2 trước đây áp dụng cho ZIP trước khi đóng gói lại. [Hồ sơ gốc](../results/validation200/submission_notes.zip) chứa manifest và notebook đã chạy.

## Tạo lại mẫu

[prepare_sets.py](prepare_sets.py) đối chiếu mẫu bằng DuckDB. [build_validation200.py](build_validation200.py) dựng hai notebook từ [notebook chung](../LM06_VIMQA.ipynb), [hàm chuẩn hóa](../score.py) và [câu hỏi](validation200_questions.json). Chỉ cần notebook tương ứng khi suy luận. [Nhãn chấm](validation200_references.json) ở máy. Mốc 3 và 100 là các phần đầu của cùng 200 ID. Nếu mất phiên, có thể chạy tiếp từ ZIP cùng cấu hình.

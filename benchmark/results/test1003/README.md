# LM06 · Kết quả final trên 1.003 câu test VIMQA

Ngày 17/12/2026, nhóm chạy bốn phiên Kaggle T4 theo [quy trình đã khóa](../../../docs/REPORT_ANALYSIS.md#3-quá-trình-thực-nghiệm). Mã đã khóa tại `5574e93`. Cả 11 ZIP có cùng cấu hình. Đã kiểm tra thứ hạng BM25, liên kết nguồn, nhánh chọn đáp án, EM và F1 trên 1.003 ID. Không điều chỉnh phương pháp theo điểm test.

## Kết quả toàn tập

| Hệ | Đúng | EM | F1 | Lấy đủ tiêu đề | Từ chối | Giây/câu |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| BM25 + Qwen | 298 | 29,71% | 41,64% | 766 | 250 | 0,76 |
| V1 | 175 | 17,45% | 23,96% | 636 | 519 | 12,50 |
| Văn bản cùng đoạn | 295 | 29,41% | 40,34% | 636 | 282 | 0,55 |
| V2 | 288 | 28,71% | 40,44% | 636 | 210 | 12,77 |
| V3 | 291 | 29,01% | 40,67% | 636 | 181 | 12,88 |
| Baseline có điều kiện | 333 | 33,20% | 45,13% | 806 | 223 | 0,76 |
| **Hybrid** | **364** | **36,29%** | **49,34%** | **806** | **126** | **3,72** |

Thời gian đối chứng văn bản chỉ gồm bước đọc lại. V2, V3 và Hybrid dùng thời gian cộng từ các bước đã chạy. Hybrid ghép dự đoán theo quy tắc đã khóa. Chi phí ước tính bao gồm cả thời gian V3 ở 21 ca bị loại vì cần đoạn ngoài top 4. Thời gian trên không bao gồm tải mô hình.

## Phân tích theo cặp

Chênh lệch EM tính bằng điểm phần trăm. Khoảng tin cậy 95% dùng bootstrap ghép cặp theo ID, 10.000 lần, seed 42.

| So sánh | Chỉ hệ đầu đúng | Chỉ hệ sau đúng | Chênh lệch | Khoảng 95% |
| --- | ---: | ---: | ---: | ---: |
| V2 so với baseline | 92 | 102 | −1,00 | [−3,69, +1,79] |
| V2 so với văn bản cùng đoạn | 55 | 62 | −0,70 | [−2,79, +1,50] |
| Hybrid so với baseline | 70 | 4 | +6,58 | [+4,99, +8,28] |
| Hybrid so với baseline có điều kiện | 31 | 0 | +3,09 | [+2,09, +4,19] |
| Hybrid so với V3 | 134 | 61 | +7,28 | [+4,59, +9,87] |

**So sánh chính.** V2 sửa đúng 113 trong 519 ca V1 từ chối. V2 chưa cho thấy lợi thế về EM so với baseline hoặc đối chứng văn bản cùng đoạn. Cả hai khoảng tin cậy chứa 0.

**Phân tích bổ sung.** Ưu tiên tiêu đề ở câu kết thúc bằng “phải không” làm thay đổi top 4 ở 149 ID và tăng ròng 35 đáp án đúng. Trong 223 ca baseline có điều kiện từ chối, Hybrid khôi phục 31 đáp án đúng, trả lời sai 66 và còn từ chối 126. Hybrid chỉ thay câu từ chối nên không thể làm giảm EM so với baseline cùng truy xuất trên tập này. Chưa thể quy toàn bộ mức tăng cho bộ ba tri thức.

## Kết quả theo nhóm

| Nhóm | Số câu | EM baseline | EM Hybrid | F1 baseline | F1 Hybrid |
| --- | ---: | ---: | ---: | ---: | ---: |
| Một tiêu đề chuẩn | 385 | 27,01% | 28,83% | 51,03% | 54,53% |
| Hai tiêu đề chuẩn | 618 | 31,39% | 40,94% | 35,80% | 46,11% |
| Hai tiêu đề, không trùng câu với train hoặc validation | 617 | 31,44% | 41,00% | 35,86% | 46,18% |
| Nhãn “đúng” | 248 | 35,89% | 54,84% | 35,89% | 54,84% |
| Nhãn “không” | 54 | 66,67% | 66,67% | 66,67% | 66,67% |
| Đáp án khác | 701 | 24,68% | 27,39% | 41,75% | 46,06% |

Trong 66 câu tăng ròng so với baseline, 47 thuộc nhãn “đúng”, 19 thuộc nhóm đáp án khác. Trên riêng 302 câu nhị phân, Hybrid đúng 172 câu, thấp hơn cách luôn đoán “đúng” (248 câu). Cần nêu hạn chế lệch nhãn. Mẫu validation 200 câu chỉ có câu hai tiêu đề và có 108 câu nhị phân, nên tránh so sánh trực tiếp điểm mẫu đó với toàn bộ test.

## Tái lập

[Điểm chi tiết theo ID](test_scores.json) · [Mã chấm](../../full.py) · [VIMQA](https://huggingface.co/datasets/nguyenlab/vimqa) · [Qwen2.5-3B-Instruct](https://huggingface.co/Qwen/Qwen2.5-3B-Instruct) · [BM25](https://github.com/dorianbrown/rank_bm25)

Từ gốc repo, sao chép 11 ZIP vào thư mục mới để giữ nguyên bảng điểm đã lưu. Dùng Python có DuckDB.

```powershell
$out = New-Item -ItemType Directory -Path (Join-Path $env:TEMP ([guid]::NewGuid().ToString()))
Copy-Item benchmark/results/test1003/lm06_test_*.zip -Destination $out.FullName
py -B -X utf8 benchmark/full.py score test $out.FullName
```

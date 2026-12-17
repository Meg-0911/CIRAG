# LM06 · Hỏi đáp nhiều bước bằng bộ ba tri thức tiếng Việt

Nhóm nghiên cứu cách kết hợp dữ kiện từ nhiều đoạn để trả lời câu hỏi tiếng Việt. Với mỗi câu hỏi [VIMQA](https://huggingface.co/datasets/nguyenlab/vimqa), hệ thống xếp hạng 10 đoạn ứng viên và dùng tối đa bốn đoạn cho một đáp án. Nhóm so sánh cách đọc trực tiếp văn bản với cách trích, chọn và sử dụng bộ ba *(chủ thể, quan hệ, đối tượng)* lấy cảm hứng từ [CIRAG](docs/2026.acl-long.1203.pdf).

[Báo cáo ACL](report/) · [Kết quả test](benchmark/results/test1003/README.md) · [Phân tích thực nghiệm](docs/REPORT_ANALYSIS.md) · [Bài toán LM06](docs/LM06_SCOPE.md)

## Kết quả trên 1.003 câu test

Đã chấm đủ 7.021 dự đoán từ 11 lô. Các hệ dùng chung Qwen2.5-3B-Instruct và BM25. EM đo tỷ lệ câu trả lời khớp hoàn toàn sau chuẩn hóa. F1 đo độ trùng token và bằng EM cho đáp án nhị phân.

| Hệ | Đúng | EM | F1 |
| --- | ---: | ---: | ---: |
| Baseline · BM25 + Qwen | 298 | 29,71% | 41,64% |
| V1 · Trả lời từ bộ ba | 175 | 17,45% | 23,96% |
| Đối chứng · Đọc đúng các đoạn V1 lấy | 295 | 29,41% | 40,34% |
| V2 · Đọc lại đoạn khi V1 từ chối | 288 | 28,71% | 40,44% |
| V3 · Thử câu nguồn trước khi đọc lại đoạn | 291 | 29,01% | 40,67% |
| Baseline ưu tiên tiêu đề có điều kiện | 333 | 33,20% | 45,13% |
| **Hybrid · Đọc văn bản trước, thử V3 khi cần** | **364** | **36,29%** | **49,34%** |

**Đọc lại đoạn** giúp V2 trả lời đúng thêm 113 câu so với V1, nhưng V2 vẫn ít hơn baseline 10 câu.

**Hybrid đúng thêm 66 câu so với baseline**, tương ứng +6,58 điểm phần trăm EM, khoảng tin cậy 95% từ +4,99 đến +8,28. Trong đó, 35 câu tăng ròng đến từ ưu tiên tiêu đề khớp nguyên cụm ở câu hỏi kết thúc bằng “phải không”. Thêm 31 câu được trả lời đúng khi baseline có điều kiện từ chối và Hybrid dùng V3 trong phạm vi bốn đoạn ban đầu. Bước này cũng biến 66 lời từ chối thành câu trả lời sai.

Ví dụ, câu hỏi về số giải Oscar của diễn viên đóng cặp với Clark Gable cần nối hai dữ kiện. Đoạn đầu xác định Vivien Leigh. Bộ ba *(Vivien Leigh, giành, giải Oscar)* bỏ mất số lượng. Đọc lại hai đoạn giúp khôi phục đáp án **2**. [Xem các ca thành công và thất bại](docs/REPORT_ANALYSIS.md#5-phân-tích-lỗi).

## Dữ liệu và thực nghiệm

| Nội dung | Tệp và thư mục |
| --- | --- |
| Dữ liệu và thử nghiệm kỹ thuật | [VIMQA](data/VIMQA/) · [Thử trên 20 câu train](benchmark/train/) |
| Phát triển trên validation | [100 câu](benchmark/results/qa_scores.json) · [Thử nghiệm A/B](benchmark/results/ab_scores.json) · [200 câu](benchmark/results/validation200/) · [Truy xuất trên 703 câu còn lại](benchmark/results/title_retrieval703.json) |
| Mã nguồn | [BM25 và Qwen](benchmark/baseline/shared.py) · [Notebook gốc](benchmark/LM06_VIMQA.ipynb) · [Tạo và chấm notebook theo lô](benchmark/full.py) · [Độ đo](benchmark/score.py) |
| Test chính thức | [11 ZIP và bảng tổng hợp](benchmark/results/test1003/) · [Điểm từng ID](benchmark/results/test1003/test_scores.json) |

Hai mẫu validation 100 và 200 câu tách biệt, đều có hai tiêu đề bằng chứng. Nhóm chỉ đo truy xuất trên 703 câu validation còn lại. Bảng chính sử dụng toàn bộ test với cấu hình khóa tại [5574e93](https://github.com/Meg-0911/CIRAG/commit/5574e93).

## Kiểm chứng trên CPU

Dùng Python 3.11 trở lên trong môi trường riêng. Từ thư mục gốc, chạy các lệnh sau. Trên Windows có thể thay `python` bằng `py`.

```sh
python -m pip install -r requirements.txt
python -B -X utf8 benchmark/reproduce.py
```

Chương trình đọc 11 ZIP, chấm 1.003 ID, tính lại các khoảng tin cậy và đối chiếu toàn bộ với bảng điểm gốc. Không cần GPU hoặc tải trọng số. Kiểm thử nhanh bằng `python -B -m unittest benchmark.test_title`.

## Chuẩn bị bản nộp

```sh
python -B -X utf8 tools/package.py
```

Lệnh tạo `dist/LM06-VIMQA.zip` từ danh sách tệp cố định, gồm ba tập dữ liệu, mã chấm, mã tạo notebook, bốn notebook suy luận final, 11 ZIP kết quả, bảng điểm và mã băm. [Hướng dẫn kèm gói](tools/SUBMISSION.md) mô tả cách kiểm tra độc lập. Tài liệu nội bộ, tệp bàn giao, cache và log không nằm trong gói.

[Bản thảo và hướng dẫn biên dịch](report/README.md) dùng mẫu ACL. [Đề bài](docs/Project_requirement.md) yêu cầu đính kèm đường dẫn Google Drive trong PDF. Các tệp phân phối được tạo trong `dist/` và không theo dõi bằng Git.

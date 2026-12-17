# LM06 · Vietnamese multi-hop question answering

Gói tái lập kết quả test của nhóm LM06. Giải nén toàn bộ, mở terminal tại thư mục chứa tệp này. Có thể chấm lại 7.021 dự đoán mà không chạy mô hình.

## 1. Chấm lại trên CPU

Dùng Python 3.11 trở lên trong môi trường riêng. Nhóm đã kiểm tra bằng Python 3.13. Trên Windows có thể thay `python` bằng `py`.

```sh
python -m pip install -r requirements.txt
python -B -X utf8 benchmark/reproduce.py
```

Sau khi cài DuckDB, lệnh chấm chạy ngoại tuyến. Chương trình kiểm tra SHA-256, đọc 11 ZIP, tính lại EM, F1 và khoảng bootstrap theo ID, đối chiếu toàn bộ với `benchmark/results/test1003/test_scores.json`. Không ghi đè kết quả gốc.

| Hệ | Số câu đúng / 1.003 | EM | F1 |
| --- | ---: | ---: | ---: |
| BM25 + Qwen | 298 | 29,71% | 41,64% |
| V1 | 175 | 17,45% | 23,96% |
| Văn bản cùng đoạn | 295 | 29,41% | 40,34% |
| V2 | 288 | 28,71% | 40,44% |
| V3 | 291 | 29,01% | 40,67% |
| Baseline có điều kiện | 333 | 33,20% | 45,13% |
| Hybrid | 364 | 36,29% | 49,34% |

## 2. Chạy lại suy luận khi cần

Bốn notebook trong `notebooks/` chạy độc lập, lần lượt chứa 300, 300, 300 và 103 câu. Nhập từng notebook vào Kaggle riêng tư, bật Internet và GPU T4 miễn phí rồi chạy từ đầu. Chỉ cần tải notebook, không tải thư mục dữ liệu hoặc kết quả. Dừng khi hết hạn mức. Mỗi notebook nhúng câu hỏi và 10 đoạn ứng viên, không có nhãn chuẩn. Lưu đủ `lm06_test_01.zip` đến `lm06_test_11.zip` vào một thư mục mới tên `rerun`, chấm trên máy bằng lệnh sau.

```sh
python -B -X utf8 benchmark/full.py score test rerun
```

Điểm mới nằm ở `rerun/test_scores.json`. Khác biệt phần cứng hoặc thư viện có thể ảnh hưởng sinh đáp án và thời gian. Đối chiếu trên cùng GPU khi so tốc độ. Thời gian Hybrid trong bảng điểm là ước tính từ các bước đã đo.

## 3. Thành phần và nguồn

- `data/VIMQA/` chứa ba tập Parquet gốc từ [nguyenlab/vimqa](https://huggingface.co/datasets/nguyenlab/vimqa), [Le và cộng sự, 2022](https://aclanthology.org/2022.lrec-1.700/). Thẻ dữ liệu ghi [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). Các bản trích câu hỏi và đoạn trong notebook được đóng gói lại từ dữ liệu này. Train và validation dùng để kiểm tra trùng câu với test.
- `benchmark/full.py` tạo notebook và chấm các lô. `LM06_VIMQA.ipynb` là mẫu mã nguồn của nhóm cho giai đoạn phát triển. Dùng bốn notebook trong `notebooks/` cho test. `v3.py` xử lý câu nguồn, `score.py` định nghĩa độ đo, `baseline/shared.py` chứa BM25 và prompt.
- Phương pháp tham khảo [CIRAG, Wei và cộng sự, 2026](https://aclanthology.org/2026.acl-long.1203/). Nhóm dùng [Qwen2.5-3B-Instruct](https://huggingface.co/Qwen/Qwen2.5-3B-Instruct) phiên bản `aa8e72537993ba99e69dfaafa59ed015b17504d1`, FP16, greedy, [rank-bm25](https://github.com/dorianbrown/rank_bm25) 0.2.2, [Transformers](https://github.com/huggingface/transformers) 4.57.3, [Accelerate](https://github.com/huggingface/accelerate) 1.12.0, [PyTorch](https://pytorch.org/) 2.11.0+cu130 và [DuckDB](https://duckdb.org/) 2.0.1.
- `SHA256SUMS` dùng để phát hiện tệp bị thiếu hoặc thay đổi sau khi giải nén. Mỗi ZIP kết quả lưu cấu hình, dự đoán cùng lịch sử truy xuất theo từng ID.

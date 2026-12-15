CIRAG / LM06 — TV2 BASELINE — KẾT QUẢ CHẠY THẬT
Ngày chạy: 15/12/2026. Nền tảng: Google Colab GPU miễn phí, Tesla T4.
Repo đối chiếu: Meg-0911/CIRAG, commit 4a625a5 (WORK_PLAN mới nhất lúc chạy).

NỘI DUNG BÀN GIAO
1. baseline_validation.zip: đủ 100 ID validation, gồm baseline_config.json,
   baseline_predictions.json và baseline_traces.json. Gửi ZIP này cho trưởng nhóm
   để dùng trực tiếp với benchmark/score.py khi TV3 có irag_validation.zip.
2. TV2_baseline_results.zip: đủ 20 ID train, có dự đoán, trace, cấu hình,
   môi trường, điểm EM/F1, baseline_example.md và mã nguồn dùng chung.
3. TV2_BM25_VIMQA_executed.ipynb: notebook có output thực của train và validation.
4. LM06_VIMQA.ipynb: notebook benchmark gốc của nhóm để chạy lại.
5. TV2_manifest.json: SHA-256 các tệp kết quả và notebook đã chạy.

CẤU HÌNH
BM25Okapi rank-bm25 0.2.2, k1=1.5, b=0.75, epsilon=0.25.
Qwen/Qwen2.5-3B-Instruct, revision aa8e72537993ba99e69dfaafa59ed015b17504d1.
FP16, greedy, do_sample=False, num_beams=1, max_new_tokens=96.
Giữ nguyên system prompt và prompt baseline của nhóm; lấy 4/10 đoạn một lượt.
Không lượng tử hóa, không cắt ngữ cảnh, không chỉnh prompt theo validation.

CÁCH CHẠY
Notebook train được mở trực tiếp từ GitHub vì Drive báo đầy dung lượng.
Sau train, thêm một ô tải notebook benchmark và validation_questions.json từ
commit 4a625a5. Ô này dùng nguyên hàm read_benchmark, baseline và run ở cell 8
của notebook benchmark, tái sử dụng cùng model Qwen đang nạp trên T4.
Chỉ thêm import/cấu hình/đường dẫn và bước tải kết quả; không thay đổi hàm
suy luận, prompt hoặc dữ liệu. Thử 3 ID đầu rồi tiếp tục đủ 100 ID.
Toàn bộ mã điều phối này và output nằm trong notebook đã chạy.
Nhãn validation không được tải vào bước suy luận Colab.

KẾT QUẢ VÀ KIỂM TRA
Train: 20/20 ID, EM=30%, F1=30%, 15/20 câu lấy đủ hai tiêu đề bằng chứng.
Thời gian train trung bình: 0,69634615 giây/câu.
Validation: 100/100 ID, thời gian trung bình 0,492776 giây/câu.
Thời gian không gồm tải mô hình. Lượt train đầu có chi phí khởi động GPU.
Đã chạy benchmark.score.read_run: đạt kiểm tra cấu hình, ID, đáp án không rỗng,
thời gian hợp lệ, tiêu đề đoạn, thứ hạng và trace. ZIP không lỗi CRC.
Chưa chấm EM/F1 validation: theo kế hoạch, trưởng nhóm chấm khi đủ hai ZIP.
Không suy luận rằng baseline tốt hơn iRAG từ 20 câu train này.

NGUỒN
https://github.com/Meg-0911/CIRAG
https://huggingface.co/datasets/nguyenlab/vimqa
https://huggingface.co/Qwen/Qwen2.5-3B-Instruct
https://github.com/dorianbrown/rank_bm25

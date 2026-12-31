# LM06 · Phase C

Chạy python -B -X utf8 -m experiments.phase_c từ thư mục CIRAG sau Phase A. Dùng experiments/phase_a/audit.csv, test_scores.json và test.parquet. Đây là phân tích hậu nghiệm trên cùng 1.003 ID test. CI percentile 95% dùng 10.000 mẫu bootstrap theo ID, seed 42, không hiệu chỉnh đa so sánh.

- ablation.csv ghi số đúng, sai, từ chối. Cột points là EM ở dòng đầu và chênh lệch EM so với dòng trước ở các dòng sau. Luật tiêu đề thêm 35 câu đúng ròng. Khi Conditional BM25 từ chối, P đọc đoạn, T đọc bộ ba, S đọc câu nguồn. TP và TSP dừng ở câu trả lời đầu tiên. P vẫn dùng truy xuất của nhánh bộ ba. Phân rã phụ thuộc thứ tự, không tách riêng hiệu ứng nhân quả.
- overlap.csv và by_reference.csv dùng 223 lần từ chối. T và P mỗi bên có 14 câu đúng riêng và cùng đúng 3 câu. TP thêm 13 câu ròng so với P vì một đáp án sai của T chặn P. Mức tăng 5,83 điểm [2,69; 9,42]. Thêm S chỉ tăng 0,45 điểm [−0,90; 1,79]. Nhóm nhãn âm chỉ có 8 câu. Không suy rộng theo loại câu hỏi.
- examples.csv liệt kê 31 câu ít nhất một nhánh đúng. Giá trị 1 là đúng, 0 từ chối, −1 sai.
- utility.csv dùng 100 × (đúng − penalty × sai) / n. So TP với P, thêm 13 đúng và 15 sai. Ngưỡng 13/15 chỉ là ước lượng điểm. Ở penalty 0,5, CI của chênh lệch chứa 0.
- numbers.csv và number_examples.csv chỉ xét toàn đáp án là số từ 1 đến 10 dạng chữ hoặc chữ số. Bỏ 0 để tránh đồng nhất nhãn phủ định. Hybrid tăng 5 câu, BM25 tăng 4 câu. Đây là kiểm tra độ nhạy, giữ nguyên EM chính thức.

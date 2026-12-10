# Kế hoạch đề xuất cho LM06

Câu hỏi thực nghiệm đề xuất là liệu truy xuất lặp bằng bộ ba có giúp trả lời đúng nhiều câu hỏi hơn RAG văn bản một lượt trên cùng tập câu hỏi và cùng các đoạn ứng viên hay không.

## Hướng đề xuất

| Hạng mục | Đề xuất |
| --- | --- |
| Dữ liệu | Nhóm đã chọn **VIMQA tiếng Việt**. Mỗi hệ thống nhận cùng câu hỏi và 10 đoạn ứng viên. Đáp án và nhãn câu bằng chứng chỉ dùng khi chọn mẫu hoặc chấm. [Tập train trong repo](../data/VIMQA/train.parquet) · [Nguồn VIMQA](https://huggingface.co/datasets/nguyenlab/vimqa) |
| Baseline và iRAG | Baseline dùng BM25 xếp hạng đoạn một lượt rồi sinh đáp án. iRAG dùng cùng bộ truy xuất và bộ sinh, trích các bộ ba có nguồn từ đoạn tìm được, dùng câu hỏi gốc và bộ ba đã giữ để đặt truy vấn tiếp. Thử tối đa 2 lượt, sau đó sinh đáp án từ các bộ ba. Phạm vi ban đầu tập trung vào vòng lặp ICI giản lược. Chỉ cân nhắc mở rộng sang câu nguồn sau khi hai cách đã chạy được. |
| Mô hình và nơi chạy | Ứng viên đầu tiên là Qwen2.5-3B-Instruct từ Hugging Face. Ưu tiên suy luận trực tiếp trong notebook GPU miễn phí trên Kaggle hoặc Google Colab, hoặc trên Hugging Face nếu có GPU miễn phí. Máy cá nhân dùng để soạn và kiểm tra mẫu nhỏ. API là tùy chọn trong hạn mức miễn phí. [Model card](https://huggingface.co/Qwen/Qwen2.5-3B-Instruct) |
| Đánh giá | Đề xuất thử 20 câu từ `train` để kiểm tra chất lượng bộ ba và đo thời gian mỗi câu. Sau lần thử, xác định số câu `validation` vừa hạn mức GPU, hướng tới 100 câu. Cố định danh sách ID, mô hình sinh và cách chấm cho cả hai hệ thống. So Exact Match và F1 của đáp án, rồi xem lại nguồn của các ca đúng/sai. Phép so sánh đánh giá tác động chung của việc thêm lượt và dùng bộ ba. |

## Phân công đợt 1 · Chạy thử trên 20 câu VIMQA

**Dữ liệu đã sẵn sàng.** [questions.json](../data/VIMQA/questions.json) chứa câu hỏi và 10 đoạn ứng viên cho mỗi ID. [references.json](../data/VIMQA/references.json) chứa đáp án và 41 câu bằng chứng để đối chiếu sau khi có dự đoán. Mẫu gồm 20 dòng đầu tiên trong [train.parquet](../data/VIMQA/train.parquet) có đúng hai tiêu đề khác nhau trong `supporting_facts.title`, theo thứ tự gốc. Văn bản, ID và chỉ số câu (bắt đầu từ 0) được giữ nguyên. [Nguồn VIMQA](https://huggingface.co/datasets/nguyenlab/vimqa)

**Cấu hình giao thử.** Cả hai notebook chỉ đọc `questions.json` khi truy xuất và sinh đáp án. Dùng chung BM25, Qwen2.5-3B-Instruct, chế độ sinh xác định (`do_sample=False`) và ngân sách tối đa 4 đoạn mỗi câu. Baseline lấy 4 đoạn trong một lượt. iRAG lấy 2 đoạn ở lượt đầu và tối đa 2 đoạn mới ở lượt sau. Chạy thử 3 ID đầu để kiểm tra luồng, sau đó chạy trên cả 20 ID bằng GPU miễn phí. Nếu thiếu tài nguyên, bàn giao các ID đã chạy cùng thời gian thực tế để trưởng nhóm quyết định bước tiếp theo.

| Người nhận | Việc triển khai | Bàn giao |
| --- | --- | --- |
| **Thành viên 2 · Baseline BM25 một lượt** | Dùng câu hỏi gốc để xếp hạng 10 đoạn theo BM25. Đưa 4 đoạn đầu vào bộ sinh và yêu cầu trả lời ngắn bằng tiếng Việt. Chia sẻ sớm hai hàm xếp hạng đoạn và gọi mô hình để thành viên 3 dùng lại. | Notebook baseline, `baseline_predictions.json` và một ví dụ đối chiếu thứ hạng hai đoạn bằng chứng với đáp án dự đoán. |
| **Thành viên 3 · iRAG bằng bộ ba** | Trích bộ ba *(chủ thể, quan hệ, đối tượng)* từ các câu của 2 đoạn đầu, lưu `title` và `sent_id` cho mỗi bộ ba. Dựa trên câu hỏi gốc, giữ các bộ ba liên quan. Nếu thiếu dữ kiện, sinh truy vấn tiếp, dùng lại BM25 để lấy đoạn mới rồi bổ sung bộ ba. Trả lời từ các bộ ba đã giữ. Trong lúc chờ hàm BM25, có thể thử bước trích bộ ba trên một đoạn của mẫu đầu tiên. | Notebook iRAG, `irag_predictions.json` và một ví dụ lần theo câu nguồn, bộ ba, truy vấn lượt hai (nếu có) và đáp án. Ghi rõ mắt xích bị thiếu nếu trả lời sai. |

**Quy cách bàn giao.** Mỗi tệp dự đoán chứa một bản ghi cho mỗi ID đã chạy, gồm `id`, `prediction`, `retrieved_titles` (theo thứ tự lấy đoạn) và `elapsed_seconds`. Ghi cấu hình, prompt và nguồn mã hoặc mô hình kế thừa trong notebook để có thể chạy lại. Định dạng chung cho phép ghép theo `id` để chấm EM/F1 và đọc lại các ca đúng/sai theo [yêu cầu thực nghiệm, mục I.3–I.5](Project_requirement.md). Phần iRAG bám theo [phạm vi LM06](LM06_SCOPE.md).

## Lịch dự kiến trong tháng 12/2026

| Thời gian | Mốc và đầu ra |
| --- | --- |
| 08–10/12 | Chuẩn bị hai tệp JSON từ VIMQA và đối chiếu nhãn bằng chứng với văn bản nguồn. |
| 11–16/12 | Cài hai notebook, thử trên cùng 3 ID đầu và kiểm tra đầu ra ghép được theo ID. |
| 17–20/12 | Chạy thử hai hệ thống trên mẫu phát triển. Kiểm tra bộ ba có khớp câu nguồn, chọn quy mô phù hợp và cố định cấu hình trước khi chạy tập đánh giá. Nếu GPU hạn chế, giảm số câu cho cả hai hệ thống. |
| 21–24/12 | Chạy trên cùng tập đánh giá. Lập bảng EM/F1 và phân tích các ca đúng, sai hoặc khó. Xác định lỗi xảy ra khi truy xuất, khi chọn quan hệ hay khi sinh đáp án. |
| 25–28/12 | Viết báo cáo tiếng Anh theo ACL Short Paper, tối đa 4 trang nội dung chính. Đưa ví dụ, sơ đồ, kết quả, phân tích và hạn chế vào thân bài. Rút hướng phát triển từ các lỗi đã quan sát. |
| 29/12 | Rà trích dẫn và PDF. Nén dữ liệu đã dùng, mã nguồn và notebook lên Google Drive, kiểm tra liên kết trong báo cáo. |
| **30/12** | **Nộp báo cáo PDF kèm liên kết Google Drive theo yêu cầu của giảng viên.** [Quy cách nộp, mục II](Project_requirement.md) |

# Kế hoạch đề xuất cho LM06

Câu hỏi thực nghiệm đề xuất là liệu truy xuất lặp bằng bộ ba có giúp trả lời đúng nhiều câu hỏi hơn RAG văn bản một lượt trên cùng tập câu hỏi và cùng các đoạn ứng viên hay không.

## Hướng đề xuất

| Hạng mục | Đề xuất |
| --- | --- |
| Dữ liệu | Lấy **HotpotQA tiếng Anh, cấu hình `distractor`** từ Hugging Face. Mỗi câu có ngữ cảnh ứng viên, đáp án và nhãn câu bằng chứng. Hai hệ thống cùng tìm trong ngữ cảnh của từng câu. Đây là phạm vi hẹp hơn kho gộp của bài báo. Chỉ bộ chấm được xem đáp án và nhãn bằng chứng. [HotpotQA trên Hugging Face](https://huggingface.co/datasets/hotpotqa/hotpot_qa) |
| Baseline và iRAG | Baseline dùng BM25 xếp hạng đoạn một lượt rồi sinh đáp án. iRAG dùng cùng bộ truy xuất và bộ sinh, trích các bộ ba có nguồn từ đoạn tìm được, dùng câu hỏi gốc và bộ ba đã giữ để đặt truy vấn tiếp. Thử tối đa 2 lượt, sau đó sinh đáp án từ các bộ ba. Phạm vi ban đầu tập trung vào vòng lặp ICI giản lược. Chỉ cân nhắc mở rộng sang câu nguồn sau khi hai cách đã chạy được. |
| Mô hình và nơi chạy | Ứng viên đầu tiên là Qwen2.5-3B-Instruct từ Hugging Face. Ưu tiên suy luận trực tiếp trong notebook GPU miễn phí trên Kaggle hoặc Google Colab, hoặc trên Hugging Face nếu có GPU miễn phí. Máy cá nhân dùng để soạn và kiểm tra mẫu nhỏ. API là tùy chọn trong hạn mức miễn phí. [Model card](https://huggingface.co/Qwen/Qwen2.5-3B-Instruct) |
| Đánh giá | Đề xuất thử 20 câu từ `train` để kiểm tra chất lượng bộ ba và đo thời gian mỗi câu. Sau lần thử, xác định số câu `validation` vừa hạn mức GPU, hướng tới 100 câu. Cố định danh sách ID, mô hình sinh và cách chấm cho cả hai hệ thống. So Exact Match và F1 của đáp án, rồi xem lại nguồn của các ca đúng/sai. Phép so sánh đánh giá tác động chung của việc thêm lượt và dùng bộ ba. |

Trước khi triển khai, trưởng nhóm duyệt bộ dữ liệu, hai cấu hình so sánh, mô hình chạy thử và phân công dưới đây. Quy mô đánh giá cuối cùng có thể quyết định sau khi biết thời gian chạy và hạn mức GPU thực tế.

## Phân công đề xuất

| Người phụ trách | Đầu việc | Phần bàn giao |
| --- | --- | --- |
| Trưởng nhóm | Thiết kế phép so sánh, viết bộ chấm EM/F1, ghép kết quả theo ID câu hỏi và phụ trách báo cáo cuối | Bộ chấm dùng chung, bảng kết quả có số câu, phân tích và bản nộp |
| Thành viên 2 | Lấy dữ liệu từ Hugging Face, kiểm tra cấu trúc/giấy phép, chuẩn bị mẫu và cài baseline một lượt | Tập câu hỏi và đoạn ứng viên có ID ổn định, dự đoán baseline, phần Data và Experimental Setup |
| Thành viên 3 | Cài iRAG, trích và chọn bộ ba kèm nguồn, tạo truy vấn lượt sau và sinh đáp án | Dự đoán theo cùng ID, ví dụ truy được về câu nguồn, sơ đồ và phần Method |

## Lịch dự kiến trong tháng 12/2026

| Thời gian | Mốc và đầu ra |
| --- | --- |
| 08–10/12 | Trưởng nhóm rà soát đề xuất và phân công. Sau khi được duyệt, thành viên 2 chọn vài mẫu có đủ hai mắt xích, thành viên 3 kiểm tra mô hình trên GPU miễn phí. |
| 11–16/12 | Thành viên 2 và 3 hoàn thiện hai hệ thống trên cùng mẫu. Trưởng nhóm kiểm tra bộ chấm, đối chiếu dự đoán theo ID và xem một ví dụ từ câu hỏi đến đáp án. |
| 17–20/12 | Chạy thử hai hệ thống trên mẫu phát triển. Kiểm tra bộ ba có khớp câu nguồn, chọn quy mô phù hợp và cố định cấu hình trước khi chạy tập đánh giá. Nếu GPU hạn chế, giảm số câu cho cả hai hệ thống. |
| 21–24/12 | Chạy trên cùng tập đánh giá. Lập bảng EM/F1 và phân tích các ca đúng, sai hoặc khó. Xác định lỗi xảy ra khi truy xuất, khi chọn quan hệ hay khi sinh đáp án. |
| 25–28/12 | Viết báo cáo tiếng Anh theo ACL Short Paper, tối đa 4 trang nội dung chính. Đưa ví dụ, sơ đồ, kết quả, phân tích và hạn chế vào thân bài. Rút hướng phát triển từ các lỗi đã quan sát. |
| 29/12 | Rà trích dẫn và PDF. Nén dữ liệu đã dùng, mã nguồn và notebook lên Google Drive, kiểm tra liên kết trong báo cáo. |
| **30/12** | **Nộp báo cáo PDF kèm liên kết Google Drive theo yêu cầu của giảng viên.** [Quy cách nộp, mục II](Project_requirement.md) |

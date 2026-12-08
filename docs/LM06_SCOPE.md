# LM06 · Hỏi đáp nhiều bước bằng bộ ba tri thức

*Building a Multi-Step Question Answering System Using Knowledge Triplet-Based iRAG* là đề tài đồ án môn Nhập môn xử lý ngôn ngữ tự nhiên. Nhóm cần xây dựng và đánh giá một hệ thống có thể nối các dữ kiện nằm ở nhiều đoạn văn để trả lời câu hỏi. CIRAG là phương pháp tham khảo cho đề tài. [Đề bài của giảng viên, mục I](Project_requirement.md)

## Hệ thống cần giải quyết việc gì?

Đầu vào là một câu hỏi và kho văn bản để tìm bằng chứng. Đầu ra là câu trả lời dựa trên những dữ kiện tìm được. Khó khăn xuất hiện khi câu hỏi ban đầu chưa chứa tên thực thể cần cho lượt tìm kiếm sau. Một bộ ba *(chủ thể, quan hệ, đối tượng)* biểu diễn một dữ kiện. Trong iRAG, hệ thống dùng dữ kiện vừa tìm được để xác định điều còn thiếu và truy xuất tiếp.

Ví dụ tự tạo dưới đây dùng câu hỏi **“Tác giả của tập truyện *Mùa gió tím* sinh ở đâu?”**

| Đoạn trong kho giả định | Dữ kiện liên quan |
| --- | --- |
| A. Tập truyện *Mùa gió tím* do An Khuê sáng tác. | (*Mùa gió tím*, tác giả, An Khuê) |
| B. Nhà văn An Khuê sinh tại Huế. | (An Khuê, nơi sinh, Huế) |
| C. Tập truyện *Mùa gió tím* ra mắt tại Đà Nẵng. | (*Mùa gió tím*, nơi ra mắt, Đà Nẵng) |

```text
Mùa gió tím ── tác giả (A) ──→ An Khuê ── nơi sinh (B) ──→ Huế
```

Lượt đầu xác định tác giả từ A. Tên **An Khuê** giúp đặt truy vấn tiếp theo “An Khuê sinh ở đâu?” và tìm đoạn B. Đáp án mong đợi là **Huế**. Đoạn C dễ được truy xuất vì trùng tên sách, nhưng địa danh trong đó chỉ nơi ra mắt. Ví dụ này cho thấy cần kiểm tra cả quan hệ lẫn thực thể khi ghép hai dữ kiện.

## CIRAG làm như thế nào?

Wei và cộng sự nêu hai khó khăn. Nếu chỉ giữ một bộ ba ở mỗi lượt, lựa chọn sai đầu tiên có thể dẫn các lượt sau đi sai hướng. Ngay cả khi chọn đúng, bộ ba ngắn đôi khi làm mất chi tiết cần để trả lời. CIRAG xử lý hai vấn đề này ở hai bước khác nhau. [Bài báo, §1 và Hình 2](2026.acl-long.1203.pdf)

1. **Tạo bộ ba ứng viên.** Ở mỗi lượt, hệ thống dùng truy vấn hiện tại để lấy các đoạn liên quan, tách câu, dùng mô hình ngôn ngữ trích bộ ba rồi xếp hạng chúng theo truy vấn. Mỗi bộ ba giữ liên kết về câu và đoạn nguồn.
2. **Tích hợp bằng chứng và truy xuất tiếp.** Dựa trên câu hỏi gốc và lịch sử các lượt, mô hình chọn một tập bộ ba cốt lõi. Việc giữ nhiều bộ ba cho phép theo dõi đồng thời các nhánh bằng chứng. Mô hình sinh truy vấn cho mắt xích còn thiếu. Vòng lặp dừng khi không còn truy vấn tiếp theo hoặc đã đạt số lượt tối đa. Hai bước đầu hợp thành *Iterative Construction–Integration* (ICI). [§3.3, Hình 2](2026.acl-long.1203.pdf)
3. **Sinh đáp án từ ngữ cảnh vừa đủ.** Sau truy xuất, mô-đun ACMG thử trả lời bằng các bộ ba tích lũy. Nếu thông tin chưa đủ, nó lần về các câu nguồn, rồi đến các đoạn nguồn. Hệ thống lấy câu trả lời ở mức đầu tiên đủ thông tin, hoặc dùng đầu ra ở mức đoạn làm mặc định. [§3.4](2026.acl-long.1203.pdf)

Tác giả còn dùng *trajectory distillation* để huấn luyện mô hình nhỏ thực hiện bước tích hợp. Mô hình lớn làm mẫu cách chọn bộ ba và đặt truy vấn qua nhiều lượt. Mô hình nhỏ học các quyết định đó để đảm nhiệm vòng lặp khi suy luận. [§3.5 và §4.3](2026.acl-long.1203.pdf)

## Bài báo kiểm chứng điều gì?

Tác giả đánh giá trên HotpotQA, 2WikiMultiHopQA và MuSiQue. Với mỗi bộ dữ liệu, họ lấy 1.000 câu hỏi từ tập validation và gộp các đoạn liên quan lẫn đoạn gây nhiễu thành kho truy xuất chung. Họ dùng Exact Match và F1 cho đáp án, Recall@3 và Recall@5 cho truy xuất. Ví dụ, trên HotpotQA với Qwen2.5-7B, Bảng 1 báo cáo F1 là **50,2** cho RAG một lượt (NativeRAG) và **67,1** cho CIRAG. Các con số thuộc thiết lập của tác giả. Phạm vi thử nghiệm của nhóm được đề xuất riêng trong [kế hoạch](WORK_PLAN.md). [§4.1–4.3 và Bảng 1](2026.acl-long.1203.pdf)

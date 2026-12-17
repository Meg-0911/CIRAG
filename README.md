# LM06 · Hỏi đáp nhiều bước bằng bộ ba tri thức

**Final test · 1.003 câu VIMQA** · [Kế hoạch đã khóa](docs/WORK_PLAN.md#1712--khóa-cấu-hình-và-chạy-final-test) · [Tạo notebook và chấm 11 lô](benchmark/full.py). Giữ bốn cấu hình gốc, thêm V3, baseline có điều kiện và Hybrid. Chỉ công bố điểm sau khi kiểm tra đủ 1.003 ID.

**Đợt 16–17/12 · 200 câu validation** · [Kết quả 4 hệ](benchmark/results/validation200/scores.json) · [V3](benchmark/results/validation200/v3_scores.json) · [Hướng dẫn](benchmark/confirm/README.md) · [TV2](benchmark/confirm/TV2_validation200.ipynb) · [TV3](benchmark/confirm/TV3_validation200.ipynb)

[Kế hoạch và kết quả](docs/WORK_PLAN.md) · [Notebook 100 câu đợt đầu](benchmark/LM06_VIMQA.ipynb) · [Điểm 100 câu](benchmark/results/qa_scores.json)

**Thăm dò ngày 17/12** · [Điểm trên 200 câu](benchmark/results/validation200/title_scores.json) · [Kiểm tra truy xuất trên 703 câu khác](benchmark/results/title_retrieval703.json). Khi chỉ ưu tiên tiêu đề cho câu kết thúc bằng “phải không” và dùng V3 nếu baseline từ chối, mô phỏng giới hạn bốn đoạn đạt 99/200 câu đúng. Chưa đo EM/F1 trên toàn bộ validation.

Mã BM25 dùng chung nằm trong [benchmark/baseline](benchmark/baseline/). Các bài chạy thử trên 20 câu train của [TV2](benchmark/train/baseline/) và [TV3](benchmark/train/irag/) dùng dữ liệu từ [data/VIMQA](data/VIMQA/). Hai ZIP validation và bảng điểm nằm trong [benchmark/results](benchmark/results/).

Cho một câu hỏi và một kho văn bản, hệ thống cần tìm và kết hợp các dữ kiện nằm ở nhiều đoạn khác nhau để đưa ra câu trả lời. Trong đề tài này, mỗi dữ kiện được biểu diễn dưới dạng bộ ba *(chủ thể, quan hệ, đối tượng)*. Hệ thống dùng bộ ba tìm được ở lượt trước để xác định thông tin cần truy xuất ở lượt sau.

Ví dụ, với câu hỏi “Tác giả của tập truyện *Mùa gió tím* sinh ở đâu?”, giả sử một đoạn cho biết *(Mùa gió tím, tác giả, An Khuê)*. Tên tác giả giúp hệ thống tìm được bộ ba *(An Khuê, nơi sinh, Huế)* trong một đoạn khác. Từ hai dữ kiện này, câu trả lời là **Huế**.

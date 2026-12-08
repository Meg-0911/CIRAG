# LM06 · Hỏi đáp nhiều bước bằng bộ ba tri thức

Cho một câu hỏi và một kho văn bản, hệ thống cần tìm và kết hợp các dữ kiện nằm ở nhiều đoạn khác nhau để đưa ra câu trả lời. Trong đề tài này, mỗi dữ kiện được biểu diễn dưới dạng bộ ba *(chủ thể, quan hệ, đối tượng)*. Hệ thống dùng bộ ba tìm được ở lượt trước để xác định thông tin cần truy xuất ở lượt sau.

Ví dụ, với câu hỏi “Tác giả của tập truyện *Mùa gió tím* sinh ở đâu?”, giả sử một đoạn cho biết *(Mùa gió tím, tác giả, An Khuê)*. Tên tác giả giúp hệ thống tìm được bộ ba *(An Khuê, nơi sinh, Huế)* trong một đoạn khác. Từ hai dữ kiện này, câu trả lời là **Huế**.

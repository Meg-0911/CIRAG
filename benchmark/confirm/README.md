# LM06 · Bàn giao benchmark 200 câu trước 20 giờ ngày 17/12/2026

Mỗi người nhận một notebook tự chứa. Chỉ chạy 200 câu **validation** đã nhúng, gồm 108 câu nhị phân và 92 câu còn lại. Làm độc lập trong hai ngày. Trưởng nhóm giữ mẫu chính thức và chấm sau khi nhận đủ hai ZIP.

## TV2 · Baseline và kiểm tra truy xuất

Dùng [TV2_validation200.ipynb](TV2_validation200.ipynb). Chịu trách nhiệm kiểm tra xếp hạng BM25 và đầu vào Qwen.

- **16/12** · Kiểm tra 3 ID đầu rồi tiếp tục đến 100 ID. Đối chiếu 10 tiêu đề trong thứ hạng với 10 đoạn gốc. Kiểm tra prompt có đủ câu của 4 đoạn đầu, đúng thứ tự và không có nhãn. Kiểm tra thời gian từng ID, loại thời gian tải mô hình.
- **17/12** · Tiếp tục đủ 200 ID. Mở ZIP và kiểm tra mỗi ID xuất hiện đúng một lần. Chọn một câu nhị phân và một câu có đáp án khác. Trong ô Markdown cuối notebook ghi ID, 4 tiêu đề, câu nguồn liên quan nếu tìm thấy, đáp án mô hình và nghi vấn về truy xuất hoặc sinh đáp án. Trưởng nhóm đối chiếu nhãn sau.
- **Giao** `TV2_validation200.zip` và `TV2_validation200_executed.ipynb` có output. Nếu sửa lỗi kỹ thuật, ghi ô đã sửa và lý do trong notebook.

## TV3 · V1, văn bản cùng đoạn và V2

Dùng [TV3_validation200.ipynb](TV3_validation200.ipynb). Chịu trách nhiệm kiểm tra đường đi của bằng chứng và điều kiện thay đáp án.

- **16/12** · Kiểm tra 3 ID đầu rồi tiếp tục đến 100 ID. Kiểm tra mỗi lượt lấy 2 tiêu đề mới, từng bộ ba được giữ có trong danh sách ứng viên và trỏ đúng câu nguồn. Đối chiếu prompt văn bản với đúng thứ tự 2 hoặc 4 đoạn V1 đã lấy. Không xếp hạng lại để tạo đối chứng.
- **17/12** · Tiếp tục đủ 200 ID. Đếm số câu đi lượt hai, số lần V1 từ chối và số lần V2 đổi đáp án. Đọc một ca V1 trả lời và một ca V1 từ chối. Ghi ID, bộ ba, câu nguồn, câu trả lời văn bản và đầu ra V2 trong ô Markdown cuối. Nếu thiếu một nhánh, ghi rõ và kiểm tra riêng quy tắc bằng chuỗi giả lập, không trộn vào ZIP.
- **Giao** `TV3_validation200.zip` và `TV3_validation200_executed.ipynb` có output. V2 giữ nguyên V1 trừ khi câu trả lời chuẩn hóa bằng “không đủ thông tin”. Đáp án “không” phải được giữ nguyên.

## Cách chạy chung

1. Mở notebook trên Kaggle riêng tư hoặc Colab, bật Internet và GPU miễn phí. Không tải thêm dữ liệu. Giữ nguyên mô hình, BM25, prompt, cách chuẩn hóa và giới hạn token.
2. Chạy đến ô `run(3, ...)` rồi kiểm tra. Chạy `run(100, ...)` rồi dùng ô tải ZIP để lưu bản dự phòng. Chạy `run(200, ...)` và dùng lại ô tải ZIP. Giao bản đủ 200 câu với tên gốc. Mỗi ZIP chứa `config.json` và `rows.json`.
3. Nếu mất phiên, đưa đúng ZIP cũ vào thư mục hiện tại của Colab hoặc đính kèm làm Kaggle Input riêng tư rồi chạy lại. Cần cùng cấu hình. Nếu hết hạn mức, dừng và giao phần đã chạy kèm ID cuối, không điền kết quả giả. Không gửi token, trọng số hoặc log cài đặt.

## Chấm lại kết quả đã nhận ngày 17/12

Từ gốc repo, lệnh sau kiểm tra hai ZIP và đối chiếu điểm với tệp đã lưu.

```powershell
$dir = "benchmark/results/validation200"
py -B benchmark/confirm/check_validation200.py "$dir/TV2_validation200.zip" "$dir/TV3_validation200.zip" --report "$dir/scores.json"
```

Hai ZIP được đóng gói lại từ các tệp JSON đã giải nén. Nội dung từng tệp đã được so theo byte. Mã SHA-256 trong manifest gốc TV2 áp dụng cho ZIP trước khi giải nén. [Tệp ghi nhận bàn giao](../results/validation200/submission_notes.zip) chứa manifest gốc, ghi chú, audit và hai notebook đã chạy.

## Trưởng nhóm · Nghiệm thu trên máy

Đặt hai ZIP trong cùng một thư mục ngoài repo. Mở PowerShell tại gốc repo, thay đường dẫn bên dưới bằng nơi nhận tệp. Dùng Python 3.10 trở lên, không cần GPU hay cài thư viện chấm.

```powershell
$inbox = "$HOME\Downloads"
py -B benchmark/confirm/check_validation200.py "$inbox\TV2_validation200.zip" "$inbox\TV3_validation200.zip"
```

Mã kiểm tra 200 ID, cấu hình, prompt văn bản, thứ tự tiêu đề, liên kết nguồn của bộ ba được giữ, nhánh V2 và thời gian. Các chỉ số EM, F1, đủ hai đoạn, từ chối ở thang 0–1. Thời gian tính bằng giây. Với đối chứng văn bản, thời gian chỉ gồm bước đọc lại đoạn và sinh đáp án. Kiểm tra thủ công các ca đã ghi chú và so sánh notebook nộp lại với bản gốc trước khi ghép mã. Không chạy mã mới nhận chỉ để chấm ZIP.

**Chỉ chuyển sang final khi** hai ZIP qua kiểm tra, cả bốn cấu hình đủ 200 ID, lỗi đã được giải thích hoặc sửa và thử lại trên mẫu train riêng. Nếu thiếu GPU hoặc một nhánh chưa chạy thật, ghi rõ trước khi quyết định. Không chọn lại mẫu dựa trên điểm.

## Tái lập và phạm vi

- [prepare_sets.py](prepare_sets.py) dùng DuckDB để tái tạo [200 ID](validation200_manifest.json) từ [VIMQA](https://huggingface.co/datasets/nguyenlab/vimqa). Mẫu là các vị trí 101–300 theo thứ tự đã khóa đợt trước. Các tệp `pilot_*.json` chỉ dành cho kiểm tra kỹ thuật trên train.
- [build_validation200.py](build_validation200.py) nhúng [câu hỏi](validation200_questions.json) vào hai notebook, kế thừa [mã nhóm](../LM06_VIMQA.ipynb) và [chuẩn hóa](../score.py). Không tải nhãn lên máy suy luận. Không chỉnh prompt, đổi mô hình hoặc lọc câu sau khi xem đầu ra.
- Mốc 3 và 100 nằm trong 200 ID. Chạy tiếp từ ZIP cùng cấu hình sẽ bỏ qua các ID đã hoàn tất. Nếu trình duyệt tự thêm hậu tố khi tải, đổi tên bản đủ 200 về đúng tên trước khi giao.
- Chỉ chạy 200 câu ở đợt này. Nhóm đã [hoàn tất benchmark test](../../docs/REPORT_ANALYSIS.md#3-quá-trình-thực-nghiệm) sau khi kiểm tra truy xuất trên 703 câu validation còn lại. Mã chấm trong thư mục này chỉ nhận mẫu 200 câu.

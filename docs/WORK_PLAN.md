# LM06 · Đánh giá đợt 1 và kế hoạch benchmark

**Đã duyệt cấu hình benchmark ngày 14/12/2026.** Đề xuất đưa lượt chạy so sánh đầu tiên lên **15–16/12**, sớm hơn lịch cũ 21–24/12. TV2 cần chạy Qwen thật để hoàn tất baseline. TV3 giữ nguyên iRAG V1 cho lượt so sánh đầu tiên. Hai bên chuẩn bị notebook song song, chưa cần chờ V2.

**Câu hỏi thực nghiệm.** Trên cùng câu hỏi VIMQA và 10 đoạn ứng viên, iRAG dùng bộ ba và tối đa hai lượt có cải thiện EM/F1 so với BM25 lấy bốn đoạn một lượt rồi trả lời bằng văn bản gốc không? So sánh này đo tác động chung của số lượt, cách biểu diễn và lượng ngữ cảnh thực dùng. Cùng giới hạn bốn đoạn vẫn có thể khác số lần gọi mô hình và thời gian.

## 1. Đánh giá hai bài bàn giao

Đã đối chiếu [20 câu hỏi](../data/VIMQA/questions.json) và [41 câu bằng chứng](../data/VIMQA/references.json) với 20 dòng đầu của [train](../data/VIMQA/train.parquet) có đúng hai tiêu đề bằng chứng khác nhau. Dữ liệu nhúng trong notebook TV2 và hai JSON TV3 giống bản gốc sau khi đọc JSON. Đây là mẫu kiểm tra kỹ thuật. Toàn bộ đáp án đều là “đúng” (15) hoặc “không” (5). Chỉ đoán “đúng” đã đạt 75% EM trên mẫu này.

| Hạng mục trên 20 câu train | TV2 · BM25 một lượt | TV3 · iRAG V1 |
| --- | ---: | ---: |
| Dự đoán Qwen đã giao | 0/20 | 20/20 |
| Tiêu đề bằng chứng lấy được / tổng số | 35/40 (87,5%) | 30/40 (75%) |
| Câu lấy đủ cả hai tiêu đề | 15/20 | 12/20 |
| EM / F1 theo cách chấm đợt 1 | Chưa có | 35% / 37% |
| Thời gian trung bình, chưa tính tải mô hình | Chưa có | 8,49 giây/câu |

**TV2 đạt phần truy xuất, còn thiếu phần sinh đáp án.** Đã chạy lại [BM25 dùng chung](../CIRAG_Shared_Components/baseline/shared.py) trên 20 câu. Top 2 lấy đủ hai tiêu đề ở 12 câu, top 4 tăng lên 15 câu. [Notebook TV2](../CIRAG_Shared_Components/notebooks/TV2_BM25_VIMQA.ipynb) có mã chấm nhúng và lưu kết quả từng ID. [Hướng dẫn bàn giao](../CIRAG_Shared_Components/baseline/SHARED_COMPONENTS_GUIDE.txt) xác nhận chưa chạy Qwen. Còn thiếu `baseline_predictions.json`, thời gian và ví dụ có đáp án thật. Chưa thể kết luận hệ nào trả lời tốt hơn.

**TV3 đạt yêu cầu chạy thử.** Đã ghép [dự đoán](../iRAG_V1/iRAG_V1/irag_predictions.json), [lịch sử truy xuất](../iRAG_V1/iRAG_V1/irag_traces.json) và [điểm](../iRAG_V1/iRAG_V1/irag_scores.json) theo 20 ID duy nhất. Tính lại khớp 7/20 câu đúng. Chạy lại BM25 khớp cả 23 lượt. Đã kiểm tra chỉ số câu, cụm đối tượng trong câu nguồn và các bộ ba được chọn. Thời gian lấy từ tệp dự đoán của TV3. Chưa chạy lại Qwen độc lập.

- **Lượt hai ít được dùng.** Chỉ 3/20 câu đi tiếp, không câu nào lấy thêm được tiêu đề chuẩn. Trong 12 câu đã lấy đủ hai đoạn, hệ thống vẫn trả lời sai 7 câu.
- **Bằng chứng mất ở nhiều bước.** Trong 41 câu nguồn được gán nhãn, 10 câu nằm ngoài đoạn đã lấy, 9 câu nằm trong đoạn đã lấy nhưng không có bộ ba ứng viên, 4 câu có ứng viên nhưng bị bỏ và 18 câu có bộ ba được giữ. Chỉ 1/20 ID giữ được bộ ba từ mọi câu nguồn chuẩn. Liên kết đúng câu chưa chứng minh bộ ba diễn đạt đúng quan hệ.
- **F1 bị cộng điểm khi từ chối.** Ở ID `b3d0f205…`, “không đủ thông tin” trùng từ “không” với nhãn nên nhận 0,4 F1. Riêng trường hợp này tạo chênh lệch 2 điểm phần trăm giữa F1 và EM. Với quy tắc nhị phân ở mục 3, F1 của V1 trên mẫu thử là 35%.

| Ca cần đọc lại | Điều quan sát được | Ý nghĩa |
| --- | --- | --- |
| [Câu 9](../iRAG_V1/iRAG_V1/irag_example.json) · `35cc910c…` | Lượt đầu đã lấy cả Forrest Gump và Robert Zemeckis. Bộ ba giữ lại thiếu IQ 75 và quan hệ đoạt Oscar. Lượt hai chọn William Wyler. | Trả lời “không” thay vì “đúng”. Ưu tiên kiểm tra mất dữ kiện khi trích và chọn trước khi tăng số đoạn. |
| Câu 15 · `a4eebf8a…` | Trả lời đúng “không” cho giả thiết bài hát phát hành năm 1900. Có bộ ba từ cả hai câu nguồn nhưng không bộ ba nào giữ năm 1963. | Đáp án đúng vẫn có thể thiếu căn cứ. Khi phân tích cần đọc nội dung bộ ba. |

## 2. Benchmark validation đã duyệt

**Đã chốt 100 ID và chạy BM25 ngày 14/12.** [Tập validation](../data/VIMQA/validation.parquet) có 1.003 câu. Lọc còn 626 câu có đúng hai tiêu đề bằng chứng khác nhau. Loại tiếp 6 câu trùng văn bản câu hỏi với train sau khi chuẩn hóa NFC, chữ thường và khoảng trắng. Sắp 620 câu còn lại theo SHA-256 của chuỗi UTF-8 `LM06-v1|` nối với ID, lấy 100 đầu tiên. Mẫu có **31 “đúng”, 10 “không”, 59 đáp án khác và 205 câu bằng chứng**. Giữ nguyên thứ tự 10 đoạn và chỉ số câu từ 0. Không dùng test.

| BM25 trên 100 câu validation | Tìm được / 200 tiêu đề | Đủ hai đoạn | Chỉ một đoạn | Không có đoạn chuẩn |
| --- | ---: | ---: | ---: | ---: |
| Top 2 theo câu hỏi gốc | 142 (71%) | 46 | 50 | 4 |
| Top 4 theo câu hỏi gốc | 170 (85%) | 72 | 26 | 2 |

[Thứ hạng từng ID và số tổng hợp](../benchmark/bm25.json) đã được kiểm tra bằng cách tính BM25 độc lập. Top 2 mô tả đầu vào lượt đầu của V1. Top 4 là đầu vào baseline. **Chưa có dự đoán Qwen trên validation.** Khi phân tích, xem riêng 54 câu còn thiếu đoạn sau top 2. Đếm xem V1 có đi tiếp và lấy thêm đúng đoạn không. Trong 46 câu đã đủ đoạn, xem thông tin nào mất khi trích, chọn hoặc trả lời.

### Phân công và mốc bàn giao

| Mốc đề xuất | Người phụ trách | Việc và đầu ra |
| --- | --- | --- |
| **14/12** | Trưởng nhóm | Giao cùng [notebook GPU](../benchmark/LM06_VIMQA.ipynb) và [tệp câu hỏi](../benchmark/validation_questions.json) cho TV2 và TV3. Giữ [nhãn chấm](../benchmark/validation_references.json) riêng. |
| **14–15/12** | TV2 | Chạy [notebook đợt 1](../CIRAG_Shared_Components/notebooks/TV2_BM25_VIMQA.ipynb) trên 3 rồi đủ 20 câu train để bổ sung dự đoán, thời gian và ví dụ. Dùng notebook mới ở chế độ `baseline` cho 100 câu validation. Giao `baseline_validation.zip`. |
| **14–15/12** | TV3 | Chạy song song chế độ `irag` cho 100 câu validation. Giữ nguyên logic và prompt [V1](../iRAG_V1/iRAG_V1/iRAG_VIMQA.ipynb). Giao `irag_validation.zip`. Đọc lại hai ca train ở mục 1 trong lúc chờ. |
| **16/12** | Trưởng nhóm | Kiểm tra hai ZIP, chấm theo ID, lập bảng chung và tách hai nhóm đáp án. Chọn ví dụ theo bốn nhóm đúng/sai của hai hệ. Nếu thiếu nhóm nào, ghi số lượng bằng 0. |
| **17–18/12** | Cả nhóm | TV2 xem lỗi thiếu đoạn và lỗi sinh dù đã đủ đoạn. TV3 lần theo câu nguồn, bộ ba và truy vấn tiếp. Trưởng nhóm tổng hợp nguyên nhân và chọn ví dụ đưa vào báo cáo. |
| **19–24/12** | Cả nhóm | Hoàn thành sơ đồ, bảng, phân tích định lượng và định tính. Nếu còn GPU và trưởng nhóm duyệt, thử thêm một biến thể dùng câu nguồn. Giữ nguyên kết quả V1. |
| **25–30/12** | Trưởng nhóm và cả nhóm | Hoàn thiện báo cáo tiếng Anh ACL Short Paper, tối đa 4 trang chính. Rà trích dẫn, PDF và liên kết Google Drive chứa dữ liệu, mã và notebook ngày 29/12. Giữ mốc nộp 30/12 theo lịch nhóm. |

### Cách chạy ngay

1. TV2 và TV3 mở **cùng notebook mới** trên Colab GPU miễn phí. Chọn `METHOD` theo bảng trên và tải đúng `validation_questions.json` khi được hỏi. Không dùng `questions.json` của đợt 1. Notebook mới kiểm tra nội dung theo SHA-256. Hai notebook cũ đều gắn với mẫu 20 câu.
2. Chạy 3 ID đầu để kiểm tra kỹ thuật rồi tiếp tục đủ 100. Ba ID này thuộc mẫu chính thức. Không chỉnh prompt theo đầu ra validation. ZIP gồm cấu hình, dự đoán và lịch sử truy xuất. Có thể chạy riêng ô tải ZIP sau mỗi 25 câu để dự phòng. Nếu mất phiên, chọn cùng phương pháp, bật `RESTORE` và nạp ZIP đã tải trong phiên có cùng cấu hình.
3. Theo thời gian TV3 đã ghi trên T4, 100 câu mất khoảng 14 phút nếu giữ tốc độ trung bình đợt 1, hoặc 28 phút nếu mỗi câu mất 16,52 giây như trung bình ba ca hai lượt. Đây là ước tính, chưa gồm tải mô hình. Khi hết hạn mức, dừng và tiếp tục ở phiên miễn phí sau. Giữ đủ 100 ID, không chấm riêng phần chạy xong trước.
4. Khi đủ cả hai ZIP, đặt chúng ở thư mục gốc của repo và chạy lệnh dưới đây. Chỉ cần Python 3.10 trở lên. [Mã chấm](../benchmark/score.py) đối chiếu cấu hình, ID, dự đoán, thứ hạng và lịch sử truy xuất trước khi ghi `benchmark/qa_scores.json`. Chọn `--out` khác nếu cần giữ nhiều lần chấm.

```powershell
py -B benchmark/score.py baseline_validation.zip irag_validation.zip
```

Để tái tạo mẫu và kiểm tra BM25, chạy `py -B benchmark/prepare.py` từ thư mục gốc với `duckdb`, `numpy` và `rank-bm25==0.2.2`. [Mã chuẩn bị](../benchmark/prepare.py) kiểm tra mã băm Parquet và danh sách ID, dùng lại mã TV2 và dừng nếu kết quả mới khác tệp đã lưu. Không cần chạy bước này trước khi dùng notebook.

## 3. Quy ước so sánh và phân tích

- **Cấu hình chung.** [BM25Okapi](https://github.com/dorianbrown/rank_bm25) với `k1=1.5`, `b=0.75`, `epsilon=0.25`, xếp trên tiêu đề và toàn bộ câu, hòa điểm giữ thứ tự gốc. [Qwen2.5-3B-Instruct](https://huggingface.co/Qwen/Qwen2.5-3B-Instruct) bản `aa8e72537993ba99e69dfaafa59ed015b17504d1`, FP16, greedy, cùng chỉ dẫn hệ thống cho đáp án và giới hạn 96 token mới. Baseline dùng 4 đoạn. V1 lấy 2 đoạn rồi tối đa 2 đoạn mới, trích và tích hợp với giới hạn 640 và 192 token, trả lời từ bộ ba đã giữ.
- **Đáp án.** Chuẩn hóa NFC, chữ thường, thay dấu câu bằng khoảng trắng, gộp khoảng trắng và giữ dấu tiếng Việt. EM so toàn chuỗi. Với nhãn “đúng” hoặc “không”, F1 bằng EM. Với các nhãn khác, F1 bằng hai lần số token chung có tính số lần xuất hiện, chia tổng số token của hai chuỗi. Từ chối “không đủ thông tin” nhận 0 khi khác đáp án. Giữ nguyên quy tắc cho cả hai hệ.
- **Bảng chính.** Báo cáo trung bình EM, F1 và chênh lệch V1 trừ baseline trên cùng 100 ID, kèm kết quả riêng cho 41 câu nhị phân và 59 câu còn lại. Các tỷ lệ trong JSON ở thang 0–1. Nhân 100 khi trình bày theo phần trăm. Báo cáo thêm tỷ lệ tiêu đề chuẩn đã lấy, tỷ lệ đủ cả hai đoạn, số đoạn trung bình, thời gian, tỷ lệ từ chối, số câu chạy lượt hai và số câu lấy thêm được tiêu đề chuẩn.
- **Thử nghiệm bổ sung nếu được duyệt.** Giữ nguyên truy xuất và lựa chọn của V1. Chỉ khi V1 từ chối, thử trả lời lại từ các câu nguồn của bộ ba đã chọn, loại trùng theo `(title, sent_id)`. Báo cáo số câu được thử lại, số câu đổi đúng/sai và chi phí tăng thêm. Cách này chỉ xử lý ca từ chối, không sửa được câu trả lời sai nhưng dứt khoát như câu 9.

**Phạm vi báo cáo.** Nhóm dùng [VIMQA](https://huggingface.co/datasets/nguyenlab/vimqa) với 10 đoạn riêng mỗi câu và ICI giản lược. [CIRAG gốc, §3.3–3.5, Hình 2 và §4.1](2026.acl-long.1203.pdf) còn xếp hạng bộ ba, huấn luyện bộ tích hợp bằng trajectory distillation, mở rộng ngữ cảnh qua ACMG và đánh giá trên kho đoạn gộp. Do khác dữ liệu và thiết lập, chỉ so sánh trực tiếp các hệ của nhóm. Bám [phạm vi LM06](LM06_SCOPE.md) và [yêu cầu của giảng viên, mục I.3–I.7 và II](Project_requirement.md).

# LM06 · Kết quả benchmark và kế hoạch tiếp theo

**Benchmark gốc ngày 15/12/2026.** Đã chấm đủ 100 cặp dự đoán trên validation. [Điểm từng ID và theo nhóm](../benchmark/results/qa_scores.json) · [Baseline](../benchmark/results/baseline_validation.zip) · [iRAG V1](../benchmark/results/irag_validation.zip)

| Hệ thống | EM | F1 | Đủ hai đoạn | Từ chối | Giây/câu |
| --- | ---: | ---: | ---: | ---: | ---: |
| BM25 + Qwen | 33% | 38,84% | 72/100 | 24/100 | 0,49 |
| iRAG V1 | 13% | 13,80% | 49/100 | 59/100 | 9,89 |

**Kết luận trên mẫu này.** Baseline cao hơn V1 20 điểm phần trăm EM và 25,04 điểm F1. Hai hệ cùng đúng 12 câu, chỉ baseline đúng 21 câu, chỉ V1 đúng 1 câu và cả hai sai 66 câu theo EM. Thời gian trung bình của V1 gấp khoảng 20 lần. Hai hệ khác cả cách truy xuất, lượng văn bản đã đọc và cách trình bày bằng chứng cho Qwen nên chưa thể quy toàn bộ chênh lệch cho bộ ba.

## 1. Phân tích V1 trên 100 câu validation

**V1 thường dừng khi còn thiếu đoạn.** Trong 54 câu chưa đủ hai tiêu đề chuẩn sau lượt đầu, 41 câu dừng và 13 câu tiếp tục. Hai câu khác vẫn chạy lượt hai dù đã đủ đoạn. Tổng cộng 15 câu chạy lượt hai, 5 câu lấy thêm được tiêu đề chuẩn và 3 câu chuyển từ thiếu sang đủ cả hai. V1 dùng trung bình 2,3 đoạn so với 4 đoạn của baseline. Các nhãn bằng chứng chỉ dùng để phân tích sau suy luận.

**Lấy đủ đoạn vẫn có thể mất dữ kiện.** Trong 49 câu V1 đã lấy đủ hai đoạn, hệ thống trả lời đúng 9, từ chối 23 và trả lời sai 17. Đối chiếu 205 câu bằng chứng trong [nhãn chấm](../benchmark/validation_references.json) với từng lượt của V1 theo cặp `(title, sent_id)` cho thấy bằng chứng bị mất ở cả ba bước.

| Trạng thái cuối của câu bằng chứng | Số câu nguồn |
| --- | ---: |
| Đoạn chứa câu chưa được lấy | 54 |
| Đã lấy đoạn nhưng không trích được bộ ba từ câu đó | 39 |
| Có bộ ba ứng viên từ câu đó nhưng không giữ lại | 40 |
| Giữ ít nhất một bộ ba từ câu đó | 72 |

Chỉ 10/100 ID có bộ ba được giữ từ mọi câu nguồn chuẩn. Việc trỏ đúng câu chưa đảm bảo bộ ba giữ đúng quan hệ. Một câu khác cũng có thể chứa bằng chứng tương đương.

**Nhóm đáp án ngoài “đúng/không” cần ưu tiên.** Trong 59 câu này, V1 từ chối 47 và trả lời đúng 4, baseline từ chối 19 và trả lời đúng 14. Trong 41 câu nhị phân, V1 đúng 9 và baseline đúng 19.

| Ví dụ validation | Quan sát và cách diễn giải |
| --- | --- |
| `655f16b3…` · Trụ sở đài phát sóng Battle Fever J | V1 tìm được TV Asahi nhưng không trích bộ ba từ câu 0 chứa địa chỉ ở Roppongi. V1 từ chối, baseline trả lời đúng. Chỉ đọc lại câu nguồn của bộ ba được giữ vẫn bỏ sót địa chỉ. |
| `ac32241a…` · Đội bóng có biệt danh The Magpies | V1 trả lời “Newcastle United F.C.”, baseline trả lời “Newcastle United”. Đây là ca duy nhất V1 thắng theo EM. Khác biệt tên gọi chưa đủ để kết luận V1 suy luận tốt hơn. Giữ điểm gốc và giải thích khi phân tích định tính. |

## 2. Hai thử nghiệm đã chạy trên Kaggle ngày 15/12

[Notebook riêng tư trên Kaggle](https://www.kaggle.com/code/megumi911/lm06-vimqa-ablation-dec15) · [Đầu ra A và B](../benchmark/results/ab_validation.zip) · [Điểm chi tiết bốn hệ](../benchmark/results/ab_scores.json)

| Biến thể | EM | F1 | Đủ hai đoạn | Từ chối | Sai → đúng / đúng → sai so với V1 |
| --- | ---: | ---: | ---: | ---: | ---: |
| A · Đọc lại đoạn khi V1 từ chối | 22% | 26,79% | 49/100 | 31/100 | 9 / 0 |
| B · Chạy đủ hai lượt | 17% | 18,97% | 70/100 | 49/100 | 5 / 1 |

**A cải thiện nhiều nhất trong hai biến thể.** Khi V1 từ chối, Qwen đọc lại đúng các đoạn đã lấy theo thứ tự cũ với prompt baseline. Trong 59 câu thử lại, 28 câu chuyển sang có đáp án và 9 câu khớp hoàn toàn, gồm 6 câu ngoài nhóm nhị phân. 41 dự đoán còn lại giữ nguyên. Ở ca TV Asahi (`655f16b3…`), A trả lời đúng địa chỉ, B trả về tên đài. A vẫn thấp hơn baseline 11 điểm EM.

**B cải thiện truy xuất nhiều hơn chất lượng trả lời.** Với 85 câu dừng sớm, giữ lịch sử lượt đầu, dùng câu hỏi gốc lấy thêm hai đoạn BM25 chưa xem rồi trích, chọn và trả lời lại từ bộ ba. Giữ kết quả của 15 câu đã chạy hai lượt. Trong 21 câu mới lấy đủ hai đoạn, chỉ 3 câu có đáp án đúng theo EM. Ở ca `9c2a1229…`, B trả lời đúng “Donnie Darko” trong khi cả V1 và A đều từ chối.

**Chi phí và giới hạn.** Tổng thời gian xử lý bổ sung cho A khoảng 39 giây, B khoảng 1.108 giây. Các số này không gồm lượt V1 đã lưu, tải mô hình hay chờ GPU. Hai thử nghiệm độc lập và dùng chung 100 ID đã phân tích để chọn thay đổi, nên kết quả có tính thăm dò.

**Điểm cần kiểm chứng.** Theo [điểm từng ID](../benchmark/results/ab_scores.json), A và baseline cùng đúng 18 câu, chỉ A đúng 4, chỉ baseline đúng 15 và cả hai sai 63. A chỉ thay câu từ chối vốn đã nhận 0 điểm, nên theo quy tắc chấm hiện tại A không thể giảm EM/F1 so với V1. Cần đo xem giữ câu trả lời từ bộ ba có lợi gì so với đọc thẳng cùng các đoạn văn.

**Chạy lại.** Từ thư mục gốc, dùng `py -B benchmark/build_kaggle.py <thư_mục_tạm> <tài_khoản>` để tạo notebook và metadata riêng tư cho Kaggle. Notebook nhúng câu hỏi và dữ liệu V1 cần thiết, không có nhãn chuẩn. Dùng GPU T4 miễn phí có Internet và dừng khi hết hạn mức. [Mã chấm A/B](../benchmark/score_ab.py) nhận thư mục chứa A.json và B.json hoặc ZIP. Chạy `py -B benchmark/score_ab.py` để đối chiếu lại ZIP đã lưu theo ID.

## 3. Benchmark 200 câu và kế hoạch chạy toàn bộ · 16–30/12

**Mục tiêu bàn giao 17/12.** TV2 và TV3 chạy độc lập trên cùng [200 ID validation](../benchmark/confirm/validation200_manifest.json). Mẫu gồm 108 câu nhị phân và 92 câu còn lại, ở vị trí 101–300 sau khi lọc và sắp xếp theo mục 4. Không trùng train hoặc 100 ID đợt đầu. Mỗi người chỉ cần notebook của mình. [Hướng dẫn chạy, khôi phục ZIP và chấm](../benchmark/confirm/README.md).

| Phụ trách | 16/12 | 17/12 · giao trước 20 giờ (đề xuất) |
| --- | --- | --- |
| [TV2](../benchmark/confirm/TV2_validation200.ipynb) | Kiểm tra 3 ID, thứ hạng BM25 và prompt 4 đoạn, tiếp tục đến 100 | Hoàn tất 200 ID, giao `TV2_validation200.zip` và notebook đã chạy kèm 2 ca kiểm tra |
| [TV3](../benchmark/confirm/TV3_validation200.ipynb) | Kiểm tra 3 ID, nguồn bộ ba, văn bản cùng đoạn và nhánh V2, tiếp tục đến 100 | Hoàn tất 200 ID, giao `TV3_validation200.zip` và notebook đã chạy kèm 2 ca kiểm tra |
| Trưởng nhóm | Giữ nhãn tách khỏi suy luận | Chạy [mã nghiệm thu](../benchmark/confirm/check_validation200.py) trên máy. Kiểm tra đủ 4 cấu hình, đối chiếu các ca lỗi và ghi nhận thay đổi trước khi chạy toàn bộ |

Lưu sau mỗi ID. Các mốc 3, 100 và 200 là lũy kế. Nếu hết hạn mức miễn phí, dừng và giữ ZIP để chạy tiếp. Chỉ chấm khi đủ hai bộ 200 ID. Dự kiến khoảng 36 phút suy luận nếu chạy nối tiếp với tốc độ cũ, chưa gồm tải mô hình và chờ GPU.

### 18–22/12 · Trưởng nhóm chạy toàn bộ

| Mốc | Phạm vi và điều kiện |
| --- | --- |
| 18/12 | Rà kết quả 200 câu. Ghép notebook chung, mở rộng mã chấm theo từng tập, thử khôi phục ZIP và kiểm tra trường hợp có một hoặc hai tiêu đề chuẩn trên train. |
| 19–20/12 | Chạy 4 cấu hình trên toàn bộ [1.003 câu validation](../data/VIMQA/validation.parquet) để chọn và khóa cấu hình. Mẫu 100 và 200 câu trước đều thuộc tập này. Không cộng thêm hoặc trộn dự đoán từ cấu hình cũ. |
| 21–22/12 | Giữ nguyên cấu hình và chạy 4 hệ trên toàn bộ [1.003 câu test](../data/VIMQA/test.parquet). Đây là bảng kết quả chính. Không chỉnh phương pháp theo điểm test. |

**Quy mô dự kiến.** Hai tập có tổng cộng 2.006 dòng, tương ứng 8.024 dự đoán cho 4 cấu hình. Ước tính 6 giờ suy luận với tốc độ cũ, tùy GPU được cấp. Chia từng tập thành 10 lô 100 và một lô 3 theo thứ tự cố định. Nếu bị ngắt, tiếp tục từ ID còn thiếu. Không báo cáo kết quả toàn tập khi chưa chạy đủ.

**Cách chấm toàn tập cần triển khai trước khi chạy.** Dùng số tiêu đề chuẩn thực tế của mỗi ID làm mẫu số recall. Tính tỷ lệ lấy đủ mọi tiêu đề, tách kết quả theo một và hai tiêu đề chuẩn. Validation có 377 và 626 câu tương ứng, test có 385 và 618 câu. Báo cáo thêm trên 617 câu test có hai tiêu đề và không trùng văn bản chuẩn hóa với train hoặc validation. Giữ nguyên bảng test đầy đủ và nêu hạn chế trùng câu hỏi giữa các tập.

### Bốn cấu hình chung

| Cấu hình | Cách tạo dự đoán cho từng ID | Câu hỏi cần trả lời |
| --- | --- | --- |
| Baseline | BM25 top 4 từ câu hỏi gốc, Qwen đọc văn bản | Phương pháp đơn giản đạt mức nào? |
| V1 | Truy xuất 2 đoạn, tối đa 2 đoạn mới, trả lời từ bộ ba như đợt trước | Kết quả cũ có lặp lại trên mẫu mới? |
| Văn bản cùng đoạn | Dùng đúng các đoạn V1 đã lấy, đúng thứ tự, với prompt baseline | Khi giữ nguyên truy xuất, đọc văn bản có tốt hơn dùng bộ ba? |
| V2 | Nếu đáp án V1 sau chuẩn hóa là “không đủ thông tin”, dùng đáp án văn bản cùng đoạn. Các trường hợp khác giữ đáp án V1 | Việc dùng bộ ba trước rồi mới đọc lại văn bản có đáng chi phí? |

**Tiết kiệm GPU.** V2 ghép từ hai đầu ra đã có, không gọi Qwen thêm. Chỉ tái sử dụng đáp án baseline khi toàn bộ prompt trùng khớp. Ghi thời gian riêng từng bước. Chi phí ước tính của V2 bằng thời gian V1 cộng thời gian đọc văn bản ở các câu từ chối. Tách số này khỏi thời gian chạy cả notebook.

### 23–24/12 · Chấm và phân tích

- **Kiểm tra đầu vào.** Chỉ chấm khi bốn cấu hình có cùng tập ID, mỗi ID đúng một dự đoán. Xác minh V1 và đối chứng văn bản dùng cùng danh sách đoạn. Kiểm tra V2 giữ nguyên mọi đáp án V1 không từ chối.
- **So sánh chính.** Tính chênh lệch EM của V2 so với baseline và so với văn bản cùng đoạn. Báo cáo số câu chỉ bên này đúng, chỉ bên kia đúng và khoảng tin cậy 95% bằng bootstrap ghép cặp theo ID, 10.000 lần, seed 42. Nếu khoảng chứa 0, ghi nhận chưa đủ bằng chứng kết luận bên nào tốt hơn. Nếu V2 thua, giữ kết quả và nêu rõ giới hạn.
- **Phân tích bổ sung.** Báo cáo F1, tỷ lệ từ chối, tỷ lệ đủ hai đoạn và giây/câu. Tách câu nhị phân và câu còn lại. Đếm riêng số ca từ chối được sửa đúng và số ca chuyển thành câu trả lời sai. So V1 với văn bản cùng đoạn trên các ID mà V1 đã trả lời để thấy khi nào bộ ba giúp hoặc làm mất thông tin.
- **Đầu ra.** Lưu cấu hình, dự đoán, lịch sử theo ID và bảng điểm. Đọc tối đa 3 ca mỗi nhóm theo thứ tự ID đã khóa, gồm V2 thắng baseline, V2 thua baseline, cả hai sai và V2 sửa đúng sau khi V1 từ chối. Các nhóm có thể giao nhau. Gắn từng nhận xét với câu nguồn, bộ ba, truy vấn và đáp án thực tế.

### 23–30/12 · Hoàn thiện báo cáo

| Ngày | Đầu ra cần hoàn tất |
| --- | --- |
| 23–24/12 | Một sơ đồ pipeline, một bảng chính trên test, một bảng thăm dò A/B trên mẫu cũ và hai ví dụ đối lập. Không gộp điểm hai mẫu. |
| 25–27/12 | Bản thảo tiếng Anh ACL Short Paper tối đa 4 trang chính. Đưa kết quả trọng tâm, nguyên nhân, hạn chế và hướng phát triển vào thân bài. Đưa prompt và bảng chi tiết vào phụ lục. |
| 28–30/12 | Chấm lại từ các tệp đã lưu, đối chiếu từng số trong PDF, rà trích dẫn, đóng gói dữ liệu, mã và notebook. Kiểm tra liên kết Google Drive ngày 29/12, giữ mốc nộp 30/12 theo lịch nhóm. |

## 4. Dữ liệu và cách chạy lại đợt đầu

**Đã chốt 100 ID và chạy BM25 ngày 14/12.** [Tập validation](../data/VIMQA/validation.parquet) có 1.003 câu. Lọc còn 626 câu có đúng hai tiêu đề bằng chứng khác nhau. Loại tiếp 6 câu trùng văn bản câu hỏi với train sau khi chuẩn hóa NFC, chữ thường và khoảng trắng. Sắp 620 câu còn lại theo SHA-256 của chuỗi UTF-8 `LM06-v1|` nối với ID, lấy 100 đầu tiên. Mẫu có **31 “đúng”, 10 “không”, 59 đáp án khác và 205 câu bằng chứng**. Giữ nguyên thứ tự 10 đoạn và chỉ số câu từ 0. Không dùng test.

| BM25 trên 100 câu validation | Tìm được / 200 tiêu đề | Đủ hai đoạn | Chỉ một đoạn | Không có đoạn chuẩn |
| --- | ---: | ---: | ---: | ---: |
| Top 2 theo câu hỏi gốc | 142 (71%) | 46 | 50 | 4 |
| Top 4 theo câu hỏi gốc | 170 (85%) | 72 | 26 | 2 |

[Thứ hạng BM25 từng ID](../benchmark/bm25.json) · [Notebook GPU](../benchmark/LM06_VIMQA.ipynb) · [Câu hỏi không kèm nhãn](../benchmark/validation_questions.json). Trên Colab GPU miễn phí, chọn `METHOD` là `baseline` hoặc `irag`, tải tệp câu hỏi, chạy 3 rồi đủ 100 ID và tải ZIP. Có thể bật `RESTORE` để tiếp tục từ ZIP cùng cấu hình.

- **Cấu hình chung.** [BM25Okapi](https://github.com/dorianbrown/rank_bm25) với `k1=1.5`, `b=0.75`, `epsilon=0.25`, xếp trên tiêu đề và toàn bộ câu, hòa điểm giữ thứ tự gốc. [Qwen2.5-3B-Instruct](https://huggingface.co/Qwen/Qwen2.5-3B-Instruct) bản `aa8e72537993ba99e69dfaafa59ed015b17504d1`, FP16, greedy, cùng chỉ dẫn hệ thống cho đáp án và giới hạn 96 token mới. Baseline dùng 4 đoạn. V1 lấy 2 đoạn rồi tối đa 2 đoạn mới, trích và tích hợp với giới hạn 640 và 192 token, trả lời từ bộ ba đã giữ.
- **Đáp án.** Chuẩn hóa NFC, chữ thường, thay dấu câu bằng khoảng trắng, gộp khoảng trắng và giữ dấu tiếng Việt. EM so toàn chuỗi. Với nhãn “đúng” hoặc “không”, F1 bằng EM. Với các nhãn khác, F1 bằng hai lần số token chung có tính số lần xuất hiện, chia tổng số token của hai chuỗi. Từ chối “không đủ thông tin” nhận 0 khi khác đáp án. Giữ nguyên quy tắc cho cả hai hệ.

**Mẫu thử train.** [TV2](../benchmark/train/baseline/TV2_baseline_results.zip) đạt EM 30%, [TV3](../benchmark/train/irag/irag_predictions.json) đạt 35% trên [20 câu train](../data/VIMQA/questions.json). Mẫu này chỉ gồm 15 nhãn “đúng” và 5 nhãn “không”. Theo quy tắc nhị phân đã duyệt, F1 bằng EM. [Điểm TV3 ban đầu](../benchmark/train/irag/irag_scores.json) cho F1 trung bình 37% do tính trùng từ “không” trong câu từ chối.

Để kiểm tra lại hai ZIP đã lưu, chạy lệnh dưới đây từ thư mục gốc repo. Chỉ cần Python 3.10 trở lên. [Mã chấm](../benchmark/score.py) đối chiếu cấu hình, ID, dự đoán, thứ hạng và lịch sử truy xuất trước khi ghi bản đối chiếu vào thư mục tạm. Chọn `--out` khác nếu cần giữ nhiều lần chấm.

```powershell
py -B benchmark/score.py benchmark/results/baseline_validation.zip benchmark/results/irag_validation.zip --out "$env:TEMP/lm06_check.json"
```

Để tái tạo mẫu và kiểm tra BM25, chạy `py -B benchmark/prepare.py` từ thư mục gốc với `duckdb`, `numpy` và `rank-bm25==0.2.2`. [Mã chuẩn bị](../benchmark/prepare.py) kiểm tra mã băm Parquet và danh sách ID, dùng lại mã TV2 và dừng nếu kết quả mới khác tệp đã lưu. Không cần chạy bước này trước khi dùng notebook.

**Phạm vi báo cáo.** Nhóm dùng [VIMQA](https://huggingface.co/datasets/nguyenlab/vimqa) với 10 đoạn riêng mỗi câu và ICI giản lược. [CIRAG gốc, §3.3–3.5, Hình 2 và §4.1](2026.acl-long.1203.pdf) còn xếp hạng bộ ba, huấn luyện bộ tích hợp bằng trajectory distillation, mở rộng ngữ cảnh qua ACMG và đánh giá trên kho đoạn gộp. Do khác dữ liệu và thiết lập, chỉ so sánh trực tiếp các hệ của nhóm. Bám [phạm vi LM06](LM06_SCOPE.md) và [yêu cầu của giảng viên, mục I.3–I.7 và II](Project_requirement.md).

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

**Đã nghiệm thu ngày 17/12.** Cả bốn hệ có đủ [200 ID validation](../benchmark/confirm/validation200_manifest.json) ở vị trí 101–300, tách biệt với mẫu 100 câu đợt đầu. [Điểm từng câu và theo nhóm](../benchmark/results/validation200/scores.json) · [TV2](../benchmark/results/validation200/TV2_validation200.zip) · [TV3](../benchmark/results/validation200/TV3_validation200.zip) · [Notebook đã chạy và ghi chú](../benchmark/results/validation200/submission_notes.zip).

| Hệ | Đúng theo EM | EM | F1 | Đủ hai đoạn | Từ chối | Giây/câu |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Baseline | 82 | 41% | 43,72% | 145 | 50 | 0,49 |
| V1 | 58 | 29% | 29,98% | 110 | 98 | 11,30 |
| Văn bản cùng đoạn | 75 | 37,5% | 41,83% | 110 | 59 | 0,41 |
| V2 | 83 | 41,5% | 45,26% | 110 | 37 | 11,51 |

Thời gian của đối chứng văn bản chỉ tính bước đọc lại và sinh đáp án. Thời gian V2 được tính từ V1 cộng bước đọc lại khi V1 từ chối. Cả hai phiên đều dùng Tesla T4.

- **V2 hơn baseline một câu.** Chỉ V2 đúng 26 câu, chỉ baseline đúng 25 câu. Khoảng tin cậy 95% cho chênh lệch EM là −6,5 đến +7,5 điểm phần trăm. So với văn bản cùng đoạn, V2 hơn 4 điểm, khoảng −2 đến +10 điểm. Cả hai khoảng đều chứa 0 (bootstrap ghép cặp 10.000 lần, seed 42).
- **Kết quả phụ thuộc loại câu.** V2 đúng 59/108 câu nhị phân so với 48/108 của baseline. Với 92 câu khác, V2 đúng 24 so với 34 của baseline. Nhóm nhị phân có 91 nhãn “đúng” và 17 nhãn “không”. Luôn đoán “đúng” sẽ đạt 84,26% trong nhóm này. Cần báo cáo riêng từng nhãn khi đánh giá cuối.
- **Đọc lại văn bản khôi phục 25 đáp án đúng.** Trong 98 câu V1 từ chối, V2 trả lời khớp 25, trả lời không khớp 36 và vẫn từ chối 37. Ví dụ ở ID `5dab4ebc…`, V2 trả lời “Manchester City F.C.”, baseline trả lời “Manchester City”. Khác biệt tên gọi cũng ảnh hưởng EM.
- **Truy xuất vẫn còn hạn chế.** V1 chạy lượt hai ở 37 câu, trong đó 27 câu chuyển từ thiếu sang đủ đoạn. Có 81 câu vẫn thiếu đoạn nhưng dừng sau lượt đầu. V2 dùng lại đúng các đoạn của V1.

### 17/12 · Thử nghiệm V3 đọc câu nguồn

[Notebook Kaggle riêng tư](https://www.kaggle.com/code/megumi911/lm06-vimqa-sentence-dec17) · [Đầu ra trên T4](../benchmark/results/validation200/sentence.json) · [Điểm V3](../benchmark/results/validation200/v3_scores.json) · [Mã tạo notebook](../benchmark/v3.py) · [Mã chấm](../benchmark/score_v3.py)

**Bằng chứng còn lại sau khi trích và chọn.** Trong 405 câu bằng chứng chuẩn, 94 nằm ở đoạn chưa lấy, 51 nằm trong đoạn đã lấy nhưng không có ứng viên, 81 có ứng viên bị loại và 179 có bộ ba được giữ. Chỉ 27/200 ID có bộ ba từ đủ mọi câu nguồn chuẩn. Các con số phản ánh liên kết nguồn, chưa đánh giá quan hệ có chính xác không.

**Thiết kế.** Theo [CIRAG §3.3–3.4, Hình 2 và phương trình 5–6](2026.acl-long.1203.pdf), thử trả lời theo thứ tự bộ ba, câu nguồn, đoạn. Nhóm dùng lại truy xuất V1, nhận diện từ chối bằng chuỗi chuẩn hóa “không đủ thông tin”. Ở mức câu, lấy các câu gắn với bộ ba đã chọn, loại trùng theo tiêu đề và chỉ số câu, giữ thứ tự đoạn truy xuất rồi thứ tự câu gốc. Ở mức cuối, nhóm dùng toàn bộ đoạn V1 đã lấy như V2. Đây là biến thể giản lược của ACMG. Chỉ thay bước sinh để so sánh được với V2.

- V1 trả lời 102 câu. Trong 98 ca từ chối, có 97 ca với tổng cộng 153 câu nguồn được gửi đến Qwen và một ca đi thẳng đến mức đoạn. Không đưa đáp án chuẩn vào notebook.
- V3 lấy đáp án cuối từ bộ ba ở 102 ca, câu nguồn ở 22 ca, đoạn ở 76 ca. Số khớp EM lần lượt là 58, 8 và 20. Tổng cộng **86/200 đúng, EM 43%, F1 45,89%, từ chối 35/200**. Ước tính 11,64 giây/câu từ thời gian từng bước, gồm các bước dùng lại. Riêng 97 lần đọc câu mới mất khoảng 36 giây suy luận, chưa tính tải mô hình.
- V3 sửa đúng 5 và làm sai 2 câu so với V2. Chênh lệch EM là +1,5 điểm phần trăm, khoảng tin cậy 95% từ −1 đến +4. So với baseline, V3 tăng 2 điểm, khoảng từ −5,5 đến +9,5. Chưa đủ bằng chứng kết luận V3 tốt hơn. Trên 92 câu ngoài nhóm nhị phân, V3 đúng 25 câu so với 24 của V2 và 34 của baseline. F1 nhóm này giảm từ 34,25% của V2 xuống 33,45%.
- **Ca đúng** `01d88d18…` · Câu nguồn tại Worcester chứa cả diện tích tổng 99,9 km² và diện tích đất 97,3 km². V3 chọn đúng 99,9 km², V2 từ chối. Câu nguồn vẫn thiếu quan hệ giữa trường và thành phố.
- **Ca sai** `41aefc36…` · Câu nguồn chỉ có năm sinh của Brian Laudrup. V3 trả lời “không” khi thiếu ngày sinh của Bobby Charlton, nên dừng trước khi đọc đoạn. V2 trả lời đúng “đúng”. Cơ chế dựa vào từ chối không phát hiện được câu trả lời sai nhưng dứt khoát.

**Đề xuất.** Giữ V2 làm so sánh chính đã định trước. Thêm V3 như phân tích bổ sung khi kiểm chứng toàn bộ vì có thể dùng lại truy xuất. Không trộn 200 câu này vào điểm test. Chạy `py -B -X utf8 benchmark/score_v3.py` để đối chiếu lại kết quả đã lưu.

### 17/12 · Ưu tiên tiêu đề và chỉ gọi V3 khi cần

[Notebook Kaggle riêng tư](https://www.kaggle.com/code/megumi911/lm06-title-validation-dec17) · [ZIP đã chạy](../benchmark/results/validation200/lm06_title200_01.zip) · [Điểm và các cặp dự đoán](../benchmark/results/validation200/title_scores.json) · [Mã tạo notebook](../benchmark/title_trial.py) · [Mã chấm](../benchmark/score_title.py)

**Thử nghiệm trên T4.** Ở lượt đầu, đưa tiêu đề có ít nhất hai từ khớp nguyên cụm trong câu hỏi sau chuẩn hóa lên trước. Giữ thứ tự BM25 trong từng nhóm. Chạy lại 88 câu đổi thứ tự top 4, dùng lại 112 câu còn lại. Với V1–V3 và đối chứng, chỉ thay 87 câu đổi top 2. Tỷ lệ lấy đủ hai tiêu đề tăng từ 83 lên 123/200 ở top 2 và từ 145 lên 161/200 ở top 4. V3 đúng thêm 6 câu nhị phân nhưng mất 6 câu ở nhóm khác, nên EM giữ nguyên.

**Mô phỏng từ dự đoán đã lưu.** Sau khi xem điểm, thử chỉ ưu tiên tiêu đề nếu câu hỏi kết thúc bằng “phải không” (`conditional`). Quy tắc này khớp 108 câu trong mẫu. Với `four`, lấy đáp án baseline trước. Nếu baseline từ chối, dùng V3 khi mọi đoạn V3 cần đều nằm trong top 4, nếu vượt thì giữ từ chối. Bản `route` cho phép vượt bốn đoạn nên chỉ dùng để kiểm tra. Không dùng nhãn để chọn nhánh cho từng câu.

| Cấu hình trên 200 câu | Đúng | EM | F1 | Từ chối |
| --- | ---: | ---: | ---: | ---: |
| V3 gốc | 86 | 43% | 45,89% | 35 |
| V3 ưu tiên tiêu đề cho mọi câu | 86 | 43% | 47,11% | 34 |
| V3 ưu tiên có điều kiện | 92 | 46% | 48,89% | 30 |
| Baseline ưu tiên có điều kiện | 87 | 43,5% | 46,22% | 46 |
| Baseline rồi V3, BM25 gốc, tối đa 4 đoạn | 90 | 45% | 48,39% | 31 |
| Baseline rồi V3, ưu tiên có điều kiện, tối đa 4 đoạn | 99 | 49,5% | 52,89% | 22 |

Trong 46 lần baseline có điều kiện từ chối, V3 giúp trả lời đúng 12 câu (11 nhãn “đúng”), sai 12 và còn từ chối 22. So với V3 gốc, phương án cuối sửa đúng 30 câu và làm sai 17 câu. Chênh lệch EM +6,5 điểm phần trăm có khoảng bootstrap 95% từ 0 đến +13,5. Mẫu đã dùng chọn quy tắc và lệch nhãn nên kết quả chỉ có giá trị thăm dò. Ước tính 3,09 giây/câu bằng cách cộng thời gian baseline và toàn bộ V3 khi từ chối, kể cả trường hợp sẽ dừng sớm. Chưa đo tốc độ trực tiếp của luồng này.

**Kiểm tra riêng truy xuất trên [703 câu validation còn lại](../benchmark/results/title_retrieval703.json).** Loại 100 và 200 ID trước. Trong 703 câu có 150 câu kết thúc bằng “phải không”. Ưu tiên có điều kiện giúp lấy đủ tiêu đề chuẩn ở top 2 từ 447 lên 482 câu, top 4 từ 568 lên 588 (thêm 22, mất 2). Cả 20 câu tăng ròng ở top 4 thuộc nhóm cần hai tiêu đề, từ 211 lên 231/326. Nhóm cần một tiêu đề giữ nguyên 357/377. Chưa đo EM/F1 trên 703 câu này.

Chạy lại bằng `py -B -X utf8 benchmark/score_title.py` và `py -B -X utf8 benchmark/check_title_retrieval.py`. Lệnh thứ hai cần DuckDB, NumPy và rank-bm25 0.2.2.

### 17/12 · Khóa cấu hình và chạy final test

**Quyết định trước khi suy luận.** Chạy thẳng trên [1.003 câu test VIMQA](../data/VIMQA/test.parquet) sau khi lưu cấu hình vào Git. Bỏ bước chạy Qwen trên toàn bộ validation. Điểm phát triển chỉ dựa trên hai mẫu 100 và 200 câu. Phần 703 câu còn lại mới kiểm tra truy xuất. Không dùng kết quả test để điều chỉnh phương pháp, chọn biến thể hay loại ID.

**Cấu hình khóa.** Dùng [mã tạo và chấm notebook](../benchmark/full.py) với `--v3 --with-hybrid`, tắt cache. Giữ BM25, Qwen2.5-3B-Instruct, phiên bản, prompt, FP16 greedy và giới hạn token ở mục 4. Giữ nguyên 10 đoạn ứng viên mỗi câu. Mỗi hệ dùng tối đa bốn đoạn cho đáp án. Mã SHA-256 của JSON đầu vào đã loại nhãn là `8c281892c817950e29e63585abafa26fce2c0ff223fb06e73bd748a7644320a8`.

| Mốc | Công việc và điều kiện hoàn tất |
| --- | --- |
| 17/12 | Chốt mã và kế hoạch trước khi chạy. Tạo notebook Kaggle riêng tư, chỉ nhúng ID, câu hỏi và đoạn ứng viên. Giữ nhãn trên máy. |
| 17–18/12 | Chạy T4 miễn phí theo thứ tự Parquet, 10 lô 100 và một lô 3. Ghi ZIP sau mỗi ID. Nếu gián đoạn, dùng lại ZIP cùng cấu hình và chỉ tiếp tục phần thiếu trong hạn mức. |
| 18–19/12 | Tải đủ 11 ZIP, đối chiếu mã băm đầu vào, cấu hình, ID, nhánh từ chối và thứ tự đoạn rồi chấm ở máy. Không báo điểm toàn tập nếu thiếu ID. |
| 20–22/12 | So sánh theo cặp, đọc ca lỗi và khóa bảng kết quả cho báo cáo. Không chỉnh phương pháp theo điểm test. |

**Cách chia phiên trên Kaggle.** Lần gửi cả 11 lô trong một notebook bị từ chối với HTTP 400. Chia thành bốn notebook riêng tư, tối đa hai phiên đồng thời. Các phần ghép lại trùng mã băm đầu vào đã khóa ở commit `5574e93`. Mỗi phần 300 câu đặt trần 105 phút, phần cuối 103 câu đặt trần 45 phút. Tổng trần là 6 giờ GPU. Không thay đổi cấu hình suy luận.

| Lô | Số câu | Notebook riêng tư |
| --- | ---: | --- |
| 01–03 | 300 | [Phần 1](https://www.kaggle.com/code/megumi911/lm06-full-test-01-03-hybrid) |
| 04–06 | 300 | [Phần 2](https://www.kaggle.com/code/megumi911/lm06-full-test-04-06-hybrid) |
| 07–09 | 300 | [Phần 3](https://www.kaggle.com/code/megumi911/lm06-full-test-07-09-hybrid) |
| 10–11 | 103 | [Phần 4](https://www.kaggle.com/code/megumi911/lm06-full-test-10-11-hybrid) |

Từ gốc repo, dùng Python có DuckDB. Vòng lặp chỉ tạo notebook trên máy. Tải các tệp `lm06_test_01.zip` đến `lm06_test_11.zip` về cùng thư mục trước khi chạy lệnh chấm.

```powershell
foreach ($first in 1,4,7,10) {
    $last = [Math]::Min(11, $first + 2)
    py -B -X utf8 benchmark/full.py build test "$env:TEMP/lm06-final-17dec-$first" --first $first --last $last --owner megumi911 --v3 --with-hybrid
}
py -B -X utf8 benchmark/full.py score test "$env:TEMP/lm06-final-results-17dec"
```

**Cách chấm.** Bảng chính bao gồm đủ 1.003 ID. Tính recall theo số tiêu đề chuẩn của từng câu. Tách 385 câu có một tiêu đề, 618 câu có hai tiêu đề và nhóm 617 câu có hai tiêu đề không trùng câu hỏi chuẩn hóa với train hoặc validation. Tách nhãn “đúng”, “không” và nhóm còn lại để thấy ảnh hưởng của lệch nhãn. Giữ quy tắc F1 và EM ở mục 4.

### Bảy cấu hình trên cùng tập test

| Cấu hình | Cách tạo dự đoán cho từng ID | Câu hỏi cần trả lời |
| --- | --- | --- |
| Baseline | BM25 top 4 từ câu hỏi gốc, Qwen đọc văn bản | Phương pháp đơn giản đạt mức nào? |
| V1 | Truy xuất 2 đoạn, tối đa 2 đoạn mới, trả lời từ bộ ba như đợt trước | Kết quả cũ có lặp lại trên mẫu mới? |
| Văn bản cùng đoạn | Dùng đúng các đoạn V1 đã lấy, đúng thứ tự, với prompt baseline | Khi giữ nguyên truy xuất, đọc văn bản có tốt hơn dùng bộ ba? |
| V2 | Nếu đáp án V1 sau chuẩn hóa là “không đủ thông tin”, dùng đáp án văn bản cùng đoạn. Các trường hợp khác giữ đáp án V1 | Việc dùng bộ ba trước rồi mới đọc lại văn bản có đáng chi phí? |
| V3 | Nếu V1 từ chối, đọc câu nguồn đã chọn rồi dùng V2 khi thiếu câu hoặc vẫn từ chối | Thu hẹp ngữ cảnh có cải thiện V2? |
| Baseline có điều kiện | Ưu tiên tiêu đề ở câu kết thúc bằng “phải không” theo quy tắc ngày 17/12 | Riêng thay đổi truy xuất giúp được bao nhiêu? |
| Hybrid | Giữ đáp án baseline có điều kiện. Nếu từ chối, dùng V3 tương ứng khi các đoạn V3 lấy đều thuộc top 4, nếu vượt thì giữ từ chối | Lợi ích so với baseline cùng truy xuất, baseline gốc và V3 gốc là bao nhiêu? |

**Phân tích bổ sung.** Hybrid dùng lại kết quả khi top 4 không đổi. Khi thứ tự đổi, chạy lại baseline có điều kiện và chỉ gọi V3 tương ứng nếu baseline đó từ chối. Mã chấm ghép các nhánh và loại đáp án vượt ngân sách. Thời gian Hybrid là ước tính, tính cả V3 khi nhánh bị loại. Báo cáo cả ba so sánh Hybrid bằng bootstrap ghép cặp. Giữ phân tích V2 đã định trước.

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

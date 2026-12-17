# LM06 · Phân tích thực nghiệm và nội dung báo cáo

Tài liệu làm việc của nhóm, cập nhật sau khi hoàn tất benchmark ngày 17/12/2026. Dùng [đề bài](Project_requirement.md) để kiểm tra yêu cầu và [bảng điểm test](../benchmark/results/test1003/test_scores.json) để đối chiếu số liệu. Bản nộp cần viết bằng tiếng Anh theo [mẫu ACL Short Paper](https://github.com/acl-org/acl-style-files).

**Kết luận nên dẫn dắt bài viết.** Trên 1.003 câu VIMQA, đọc bộ ba trước rồi quay lại văn bản khi thiếu thông tin (V2) chưa vượt baseline. Cách làm có kết quả tốt nhất trong bảy cấu hình là ưu tiên tiêu đề ở một nhóm câu hỏi, đọc văn bản trước và chỉ dùng nhánh bộ ba khi mô hình từ chối. Hybrid đúng 364 câu, hơn baseline 66 câu. Có thể tách mức tăng thành **35 câu từ thay đổi truy xuất và 31 câu từ bước trả lời lại**. Chỉ 17 trong 31 câu sau lấy đáp án cuối trực tiếp từ bộ ba.

[1. Bố cục báo cáo](#1-bố-cục-báo-cáo) · [2. Phương pháp](#2-phương-pháp) · [3. Quá trình thực nghiệm](#3-quá-trình-thực-nghiệm) · [4. Kết quả test](#4-kết-quả-test) · [5. Phân tích lỗi](#5-phân-tích-lỗi) · [6. Giới hạn và hướng phát triển](#6-giới-hạn-và-hướng-phát-triển) · [7. Tái lập và nộp bài](#7-tái-lập-và-nộp-bài)

## 1. Bố cục báo cáo

**Tên gợi ý** — *When Do Knowledge Triples Help Vietnamese Multi-hop Question Answering?*

Ba câu hỏi nghiên cứu giúp nối lý do thiết kế với phép so sánh. Giữ thứ tự này khi trình bày, kể cả khi kết quả của giả thuyết đầu tiên thấp hơn kỳ vọng.

| Câu hỏi | Phép so sánh | Điều cần làm rõ |
| --- | --- | --- |
| RQ1. Khi đã lấy cùng đoạn, biểu diễn bộ ba có giữ đủ thông tin để trả lời? | V1 với đối chứng văn bản cùng đoạn | Tách ảnh hưởng của cách trình bày bằng chứng khỏi lựa chọn đoạn. |
| RQ2. Đọc lại văn bản sau khi từ chối có bù được mất mát? | **V2 với baseline và đối chứng** là so sánh chính đã định trước. V3 với V2 là phân tích bổ sung. | Phân biệt số câu cứu được so với V1 và lợi thế so với đọc thẳng văn bản. |
| RQ3. Nếu đọc văn bản trước thì khi nào nên gọi V3? | Hybrid với baseline gốc, baseline có điều kiện và V3 | Đo riêng tác động của thứ hạng, bước trả lời lại và chi phí ước tính. |

### Phân bổ bốn trang chính

| Trang gợi ý | Mục trong đề bài | Nội dung nên viết |
| --- | --- | --- |
| 1 | **Abstract** | Khoảng 100–130 từ. Nêu bài toán tiếng Việt, 10 đoạn mỗi câu, mô hình dùng chung, phép so sánh chính và kết quả Hybrid so với baseline. Ghi rõ 1.003 câu test. |
| 1 | **1. Introduction** | Bộ ba gọn nhưng dễ mất số lượng, thời gian hoặc quan hệ. Đặt RQ1–RQ3. Cuối phần nêu đóng góp gồm đối chứng cùng đoạn, phân tích mất bằng chứng và kiểm chứng Hybrid trên test. |
| 1 | **2. Problem Description / Background** | Nêu đầu vào, đầu ra, giới hạn bốn đoạn, ví dụ Clark Gable ở mục 2. Hình cần cho thấy có 10 ứng viên và hai tài liệu chứa dữ kiện cần nối. |
| 1–2 | **3. Related Work** | Dùng VIMQA để giải thích nhiệm vụ, BM25 làm nền truy xuất, CIRAG để giải thích tích hợp bộ ba và mở rộng ngữ cảnh. Chỉ rõ khác biệt ở bảng mục 2. |
| 2 | **4. Method** | Một sơ đồ, quy tắc chọn nhánh, điều kiện dừng và định nghĩa từng hệ. Phân biệt V3 dùng ba mức bằng chứng với Hybrid quyết định khi nào cần V3. |
| 2 | **5. Experimental Setup** | Mô tả ba tập, cách chọn hai mẫu phát triển, việc chỉ đo truy xuất trên 703 câu còn lại, Qwen cố định, ngân sách, EM/F1, kiểm tra trùng và bootstrap theo ID. |
| 3–4 | **6. Results and Analysis** | Dành nhiều chỗ nhất cho bảng test bảy hệ, kết quả âm của V2, phân rã 35 + 31, chi phí và hai ca đối lập. Dùng một dòng riêng cho 617 câu hai tiêu đề không trùng. |
| 4 | **7. Conclusion and Future Work** | Trả lời ba câu hỏi nghiên cứu, nhấn mạnh lệch nhãn và giới hạn của quy tắc từ chối. Chọn hai hướng có thể kiểm chứng ở mục 6. |
| 4 | **8. Summarization of the proposed method** | Tóm tắt trong hai hoặc ba câu cách ưu tiên tiêu đề, gọi V3 sau khi từ chối và kiểm soát ngân sách. Nêu rõ đây là đề xuất của nhóm trong thiết lập VIMQA. |
| 4 | **9. Data, source code and notebook** | Dẫn liên kết Google Drive tới gói đã kiểm tra quyền truy cập. Mô tả ngắn cách tái tạo notebook và chấm ZIP. |

**References** nằm ngoài giới hạn bốn trang. **Appendix** nên chứa prompt chính xác, cấu hình môi trường, bảng phát triển 100/200 câu, chi tiết theo nhãn, mã ID đầy đủ và các ca bổ sung. Giữ kết quả chính, lời giải thích và hạn chế quan trọng trong thân bài. Không cần kể lịch giao việc theo ngày trong bài tiếng Anh.

## 2. Phương pháp

### Bài toán và ví dụ

Với một câu hỏi tiếng Việt và 10 đoạn ứng viên có tiêu đề, hệ thống chọn tối đa bốn đoạn khác nhau cho mỗi đáp án. Đầu ra là chuỗi ngắn, “đúng”, “không” hoặc “không đủ thông tin”. Tên tài liệu, chỉ số câu bằng chứng và nhãn đáp án chuẩn phục vụ chấm điểm ở máy. Khi suy luận, mô hình nhìn thấy tiêu đề của từng ứng viên nhưng không biết tiêu đề nào là chuẩn.

**Ví dụ test `a2c06f07…`.** “Diễn viên đóng cặp với Clark Gable trong bộ phim Cuốn theo chiều gió giành được mấy giải Oscar?” Đoạn *Clark Gable*, câu 0, xác định người đóng cặp là Vivien Leigh. Đoạn *Vivien Leigh*, câu 1, nêu số giải. Đáp án kỳ vọng là **2**. Chỉ số câu trong dữ liệu bắt đầu từ 0. Có thể dùng ví dụ này xuyên suốt từ phát biểu bài toán đến phân tích lỗi.

### Từ CIRAG đến thiết kế của nhóm

Đối chiếu [Wei và cộng sự, 2026, §3.3–3.5, Hình 2 và §4.1](2026.acl-long.1203.pdf) với [notebook của nhóm](../benchmark/LM06_VIMQA.ipynb) và [mã final](../benchmark/full.py).

| Thành phần | CIRAG gốc | LM06 |
| --- | --- | --- |
| Truy xuất | Gộp các đoạn của 1.000 câu validation mỗi bộ HotpotQA, 2WikiMultiHopQA và MuSiQue thành kho theo bộ. | BM25 xếp hạng 10 ứng viên riêng của từng câu VIMQA. Chỉ so điểm giữa các hệ của nhóm. |
| ICI, §3.3 | Xây dựng và xếp hạng bộ ba ứng viên, tích hợp tập cốt lõi dựa trên lịch sử và sinh truy vấn mới. | Qwen trích bộ ba có nguồn, chọn ứng viên bằng chỉ số và sinh truy vấn tiếp. Tối đa hai lượt, không có bộ xếp hạng bộ ba riêng. |
| Nguồn và ACMG, §3.3–3.4 | Ánh xạ bộ ba về câu và tài liệu. Thử ngữ cảnh từ bộ ba đến câu rồi đoạn, kiểm tra tín hiệu từ chối. | V3 dùng câu nguồn của bộ ba được chọn. Mức đoạn dùng toàn bộ đoạn V1 đã lấy, kể cả đoạn không có bộ ba được giữ. Hybrid bổ sung bước đọc văn bản trước V3. |
| Huấn luyện, §3.5 | Dùng quỹ đạo suy luận từ mô hình giáo viên để huấn luyện bộ tích hợp. | Dùng nguyên trọng số Qwen với prompt cố định, không huấn luyện hay chưng cất. |

### Luồng quyết định cho một câu

```mermaid
flowchart TD
    Q["Câu hỏi và 10 đoạn"] --> R["Xếp hạng BM25"]
    R --> C{"Kết thúc bằng “phải không”?"}
    C -->|Có| T["Ưu tiên tiêu đề khớp nguyên cụm"]
    C -->|Không| B["Đọc 4 đoạn đầu bằng Qwen"]
    T --> B
    B --> D{"Baseline từ chối?"}
    D -->|Không| Y["Giữ đáp án văn bản"]
    D -->|Có| I["V1 lấy 2 đoạn, có thể lấy thêm 2"]
    I --> K{"Mọi đoạn thuộc top 4 ban đầu?"}
    K -->|Không| N["Giữ từ chối"]
    K -->|Có| G["V3 thử bộ ba, câu nguồn, rồi đoạn"]
    G --> A["Lấy câu trả lời đầu tiên hoặc đầu ra mức đoạn"]
```

Đây là **quy tắc chọn đáp án Hybrid**. Để so sánh các hệ, notebook vẫn chạy các nhánh đối chứng độc lập. Mã chấm ghép đầu ra đã lưu, kể cả kiểm tra ngân sách sau khi V3 chạy. Vì thế không dùng tổng thời gian notebook làm độ trễ Hybrid.

| Tên trong bảng | Quy tắc tạo dự đoán |
| --- | --- |
| Baseline | Xếp BM25 theo câu hỏi gốc, đưa bốn đoạn đầu cho Qwen. |
| V1 | Lấy hai đoạn, trích bộ ba, tích hợp và sinh truy vấn. Nếu có truy vấn thì lấy thêm hai đoạn chưa đọc. Nếu lượt đầu trống cả lịch sử lẫn truy vấn, thử lại câu hỏi gốc trên các đoạn còn lại. Trả lời từ bộ ba đã giữ. |
| Văn bản cùng đoạn | Đưa đúng các đoạn V1 lấy, đúng thứ tự, vào prompt baseline. |
| V2 | Giữ câu trả lời V1. Khi V1 từ chối, thay bằng kết quả văn bản cùng đoạn. |
| V3 | Nếu V1 từ chối, đọc các câu nguồn đã chọn, loại trùng theo tiêu đề và chỉ số câu. Nếu thiếu nguồn hoặc vẫn từ chối, dùng đáp án V2. |
| Baseline có điều kiện | Nếu hai token cuối của câu hỏi chuẩn hóa là “phải không”, đưa các tiêu đề dài ít nhất hai token khớp nguyên cụm lên trước ở lượt đầu. Giữ thứ tự BM25 trong từng nhóm. |
| Hybrid | Dùng baseline có điều kiện. Chỉ khi từ chối mới xét V3 với cùng quy tắc lượt đầu. Giữ từ chối nếu V3 cần bất kỳ đoạn nào ngoài bốn đoạn ban đầu. |

### Dữ liệu, cấu hình và cách chấm

- **Nguồn.** [VIMQA, Le và cộng sự, 2022](../data/VIMQA/2022.lrec-1.700.pdf) dựa trên Wikipedia tiếng Việt. [Bản dữ liệu dùng trong repo](../data/VIMQA/) có 8.041 câu train, 1.003 validation và 1.003 test. Train phục vụ kiểm tra kỹ thuật và đối chiếu trùng lặp. Nhóm không dùng các bộ dữ liệu khác trong repo cho benchmark này.
- **Đầu vào.** Giữ thứ tự ứng viên và câu nguồn. Chỉ nhúng ID, câu hỏi và các đoạn gồm tiêu đề, danh sách câu. Xác minh ID, cấu hình và SHA-256 theo lô. Câu trùng giữa các tập được xác định bằng NFC, chữ thường và gộp khoảng trắng. Giữ nguyên toàn bộ test và báo cáo riêng nhóm hai tiêu đề không trùng.
- **Thiết lập.** [BM25Okapi](../benchmark/baseline/shared.py) trên tiêu đề và nội dung, `k1=1.5`, `b=0.75`, `epsilon=0.25`, hòa điểm theo thứ tự gốc. [Qwen2.5-3B-Instruct](https://huggingface.co/Qwen/Qwen2.5-3B-Instruct) phiên bản `aa8e72537993ba99e69dfaafa59ed015b17504d1`, FP16, greedy, tối đa 640/192/96 token mới cho trích, tích hợp và trả lời. Tắt cache trích bộ ba khi chạy final.
- **Đáp án.** [Mã chấm](../benchmark/score.py) chuẩn hóa NFC, chữ thường, thay dấu câu bằng khoảng trắng, gộp khoảng trắng và giữ dấu tiếng Việt. EM đòi khớp toàn chuỗi. Với nhãn nhị phân hoặc dự đoán từ chối, F1 bằng EM. Các ca còn lại dùng hai lần số token chung có tính số lần lặp, chia tổng độ dài hai chuỗi token. Lấy trung bình theo câu.
- **Truy xuất.** Recall tiêu đề mỗi câu bằng số tiêu đề chuẩn tìm được chia số tiêu đề chuẩn thực tế. “Lấy đủ” đòi tất cả tiêu đề chuẩn có mặt. Trên test, 385 câu có một tiêu đề và 618 câu có hai tiêu đề. Hai tiêu đề là đặc điểm của nhãn bằng chứng, không bảo đảm mô hình đã thực hiện hai bước suy luận.
- **Độ bất định.** Lấy chênh lệch EM theo cùng ID, lấy mẫu lại 10.000 lần có hoàn lại, seed 42, báo khoảng phân vị 95%. Khi khoảng chứa 0, dữ liệu chưa đủ để kết luận hệ nào hơn. Không áp dụng khoảng này cho F1 hay độ trễ.

## 3. Quá trình thực nghiệm

### Giai đoạn 1 · Xác định phạm vi và thử trên train

Từ [phạm vi LM06](LM06_SCOPE.md), nhóm chọn VIMQA để nghiên cứu hỏi đáp tiếng Việt có bằng chứng cấp câu. Mười đoạn cố định giúp so sánh cách dùng bằng chứng với chi phí phù hợp T4 miễn phí. Đổi lại, kết quả chỉ mô tả truy xuất trong tập ứng viên nhỏ.

[TV2](../benchmark/train/baseline/) chuẩn bị BM25 và baseline đọc đoạn. [TV3](../benchmark/train/irag/) triển khai vòng lặp bộ ba. Trên [20 câu train](../data/VIMQA/questions.json), baseline đạt EM 30%, V1 đạt 35%. Cả mẫu chỉ có 15 nhãn “đúng” và 5 nhãn “không”. Cách tính F1 cũ có thể tính trùng từ “không” trong câu từ chối, nên nhóm thống nhất F1 nhị phân bằng EM. Mẫu này kiểm tra đường chạy và quy tắc chấm, chưa đủ để chọn hệ.

### Giai đoạn 2 · 14–15/12, kiểm tra giả thuyết ban đầu

[Mã chọn mẫu](../benchmark/prepare.py) lọc 1.003 câu validation còn 626 câu có hai tiêu đề chuẩn, bỏ 6 câu trùng văn bản chuẩn hóa với train. Sắp 620 ID theo SHA-256 của chuỗi `LM06-v1|` nối với ID. Dùng 100 câu đầu, gồm 31 “đúng”, 10 “không” và 59 đáp án khác. [BM25](../benchmark/bm25.json) lấy đủ hai tiêu đề ở 46 câu với top 2 và 72 câu với top 4.

| Trên cùng 100 câu | EM | F1 | Đủ hai tiêu đề | Từ chối |
| --- | ---: | ---: | ---: | ---: |
| Baseline | 33% | 38,84% | 72 | 24 |
| V1 | 13% | 13,80% | 49 | 59 |
| A · V1 từ chối thì đọc lại các đoạn đã lấy | 22% | 26,79% | 49 | 31 |
| B · Buộc chạy đủ hai lượt | 17% | 18,97% | 70 | 49 |

**Chẩn đoán.** Trong 54 ca thiếu bằng chứng sau lượt đầu, 41 ca dừng sớm. Trong 49 ca cuối cùng đủ cả hai tiêu đề, V1 chỉ đúng 9. Khi đối chiếu 205 câu nguồn chuẩn, 54 nằm ngoài các đoạn đã lấy, 39 không sinh được ứng viên từ câu đó, 40 có ứng viên bị loại và 72 có bộ ba được giữ. Chỉ 10 ID có bộ ba được giữ từ mọi câu nguồn chuẩn. Liên kết tới đúng câu chưa đảm bảo trích đúng quan hệ.

**Quyết định.** B giúp thêm 21 ca đủ tiêu đề nhưng chỉ tăng ròng 4 đáp án đúng. A không đổi truy xuất vẫn tăng 9 đáp án đúng. Nhóm giữ A thành V2 và thêm đối chứng đọc đúng các đoạn V1 để kiểm tra vai trò của bộ ba. [Điểm gốc](../benchmark/results/qa_scores.json) · [Điểm A/B](../benchmark/results/ab_scores.json) · [Notebook A/B](https://www.kaggle.com/code/megumi911/lm06-vimqa-ablation-dec15)

### Giai đoạn 3 · 16–17/12, kiểm chứng trên 200 ID tiếp theo

[Manifest 200 câu](../benchmark/confirm/validation200_manifest.json) dùng vị trí 101–300, không trùng 100 ID đầu. TV2 chạy [baseline](../benchmark/confirm/TV2_validation200.ipynb), TV3 chạy [V1, đối chứng và V2](../benchmark/confirm/TV3_validation200.ipynb). Nhóm kiểm tra [hai ZIP và cấu hình](../benchmark/confirm/check_validation200.py), cùng tập ID, nguồn của bộ ba và nhánh xử lý từ chối.

| Hệ | Đúng / 200 | EM | F1 | Từ chối |
| --- | ---: | ---: | ---: | ---: |
| Baseline | 82 | 41,0% | 43,72% | 50 |
| V1 | 58 | 29,0% | 29,98% | 98 |
| Văn bản cùng đoạn | 75 | 37,5% | 41,83% | 59 |
| V2 | 83 | 41,5% | 45,26% | 37 |
| V3 | 86 | 43,0% | 45,89% | 35 |

**V2.** Trong 98 ca V1 từ chối, đọc lại đoạn sửa đúng 25, trả lời sai 36 và vẫn từ chối 37. So với baseline, V2 đúng thêm 26 và mất 25. Khoảng 95% cho chênh lệch EM từ −6,5 đến +7,5 điểm phần trăm. V2 đúng 59/108 câu nhị phân so với 48 của baseline, nhưng chỉ đúng 24/92 câu còn lại so với 34. [Bảng bốn hệ](../benchmark/results/validation200/scores.json)

**V3.** Trong 405 câu nguồn chuẩn, 94 nằm ngoài đoạn đã lấy, 51 không có ứng viên, 81 có ứng viên bị loại và 179 có bộ ba được giữ. Nhóm thử đọc lại câu nguồn trước khi dùng đoạn. Trong 98 ca từ chối, 97 ca có câu nguồn để chạy Qwen và một ca đi thẳng đến đoạn. Đáp án cuối đến từ bộ ba ở 102 ca, câu ở 22 ca và đoạn ở 76 ca. So với V2, V3 sửa đúng 5 và làm sai 2. Kết quả gợi ý thử thay đổi truy xuất và thứ tự đọc. [Điểm V3](../benchmark/results/validation200/v3_scores.json) · [Notebook V3](https://www.kaggle.com/code/megumi911/lm06-vimqa-sentence-dec17)

### Giai đoạn 4 · 17/12, thử ưu tiên tiêu đề và đảo thứ tự đọc

1. **Ưu tiên tiêu đề ở mọi câu.** Chạy lại 88 câu đổi top 4 trên [Kaggle](https://www.kaggle.com/code/megumi911/lm06-title-validation-dec17). Dùng lại 112 đầu ra không đổi. Riêng nhánh V1–V3 chỉ thay 87 câu đổi top 2. Số ca đủ hai tiêu đề tăng từ 83 lên 123 ở top 2 và từ 145 lên 161 ở top 4. V3 đúng thêm 6 câu nhị phân nhưng mất 6 câu khác, nên EM vẫn 43%.
2. **Thu hẹp quy tắc sau khi xem điểm.** Chỉ ưu tiên khi câu kết thúc bằng “phải không”. V3 tương ứng đúng 92/200. Khi đảo thứ tự để đọc đoạn trước và chỉ xét V3 sau từ chối, [mô phỏng giới hạn bốn đoạn](../benchmark/results/validation200/title_scores.json) đạt 90/200 với BM25 gốc, 94/200 nếu luôn ưu tiên tiêu đề và 99/200 với quy tắc có điều kiện. Mức 49,5% EM và 52,89% F1 chịu ảnh hưởng của việc chọn quy tắc trên chính mẫu này.
3. **Kiểm tra ngoài hai mẫu.** Trên [703 câu validation còn lại](../benchmark/results/title_retrieval703.json), ưu tiên có điều kiện giúp lấy đủ tiêu đề từ 447 lên 482 câu ở top 2 và từ 568 lên 588 ở top 4. Mức tăng ròng 20 câu top 4 đến từ nhóm hai tiêu đề, từ 211 lên 231/326. Mẫu 703 gồm cả 377 câu một tiêu đề và 326 câu hai tiêu đề. Nhóm chỉ đo truy xuất, chưa chạy Qwen để lấy EM/F1 cho phần này.

### Giai đoạn 5 · 17/12, khóa cấu hình và hoàn tất test

Kế hoạch ban đầu dự kiến chạy Qwen trên toàn bộ validation rồi mới test. Nhóm quyết định chuyển thẳng sang test sau hai mẫu phát triển và lần kiểm tra truy xuất bổ sung. [Commit 5574e93](https://github.com/Meg-0911/CIRAG/commit/5574e93) cố định mô hình, bảy cấu hình, quy tắc ghép và mã chấm trước suy luận. Không cộng kết quả validation vào test.

Kaggle từ chối notebook chứa toàn bộ dữ liệu với HTTP 400. Nhóm [chia bốn phiên](https://github.com/Meg-0911/CIRAG/commit/d4c3095), kiểm tra mã băm sau khi ghép và giữ nguyên thứ tự Parquet. Sau khi tải đủ 11 ZIP, nhóm đối chiếu 1.003 ID, 7.021 dự đoán và 1.017 lịch sử truy xuất. Các lịch sử gồm 1.003 lần chạy V1 gốc và 14 lần cần chạy thêm nhánh thay đổi thứ hạng sau từ chối.

| Phiên T4 riêng tư | Lô | Số câu | Tệp đầu ra |
| --- | --- | ---: | --- |
| [Phần 1](https://www.kaggle.com/code/megumi911/lm06-full-test-01-03-hybrid) | 01–03 | 300 | `lm06_test_01.zip` đến `03.zip` |
| [Phần 2](https://www.kaggle.com/code/megumi911/lm06-full-test-04-06-hybrid) | 04–06 | 300 | `lm06_test_04.zip` đến `06.zip` |
| [Phần 3](https://www.kaggle.com/code/megumi911/lm06-full-test-07-09-hybrid) | 07–09 | 300 | `lm06_test_07.zip` đến `09.zip` |
| [Phần 4](https://www.kaggle.com/code/megumi911/lm06-full-test-10-11-hybrid) | 10–11 | 103 | `lm06_test_10.zip` và `11.zip` |

## 4. Kết quả test

[Bảng điểm chi tiết](../benchmark/results/test1003/test_scores.json) · [Kết quả theo nhóm và khoảng tin cậy](../benchmark/results/test1003/README.md) · [Các ZIP gốc](../benchmark/results/test1003/)

| Hệ | Đúng / 1.003 | EM | F1 | Đủ tiêu đề | Từ chối | Giây/câu |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| BM25 + Qwen | 298 | 29,71% | 41,64% | 766 | 250 | 0,76 |
| V1 | 175 | 17,45% | 23,96% | 636 | 519 | 12,50 |
| Văn bản cùng đoạn | 295 | 29,41% | 40,34% | 636 | 282 | 0,55 |
| V2 | 288 | 28,71% | 40,44% | 636 | 210 | 12,77 |
| V3 | 291 | 29,01% | 40,67% | 636 | 181 | 12,88 |
| Baseline có điều kiện | 333 | 33,20% | 45,13% | 806 | 223 | 0,76 |
| **Hybrid** | **364** | **36,29%** | **49,34%** | **806** | **126** | **3,72** |

Thời gian đối chứng chỉ tính bước đọc lại. Chi phí V2, V3 và Hybrid được cộng từ các bước đã chạy, loại thời gian tải mô hình. Ước tính Hybrid tính cả V3 ở 21 ca vượt ngân sách và bị loại. Để khẳng định tốc độ thực tế cần đo trực tiếp luồng có dừng sớm.

### RQ1 · Thông tin mất ở đâu?

V1 và đối chứng dùng cùng đoạn, cùng thứ tự. Đối chứng đúng 295 câu, V1 đúng 175. Trong 484 câu V1 thực sự đưa ra đáp án, chỉ V1 đúng 55, chỉ đối chứng đúng 62, cả hai đúng 120 và cả hai sai 247. Chênh lệch trên nhóm này chỉ là 7 câu. **113 trong 120 câu chênh lệch ròng** đến từ các trường hợp V1 từ chối mà đọc văn bản trả lời đúng.

V1 dừng sau một lượt ở 842 câu, trong đó 316 câu còn thiếu tiêu đề chuẩn. Ngay cả khi lấy đủ tiêu đề, V1 chỉ đúng 134/636. Hai chỗ cần phân tích riêng là quyết định dừng và lượng thông tin giữ lại trong bộ ba.

### RQ2 · Đọc lại có giúp V2 vượt đối chứng?

Trong 519 ca V1 từ chối, V2 sửa đúng 113, trả lời sai 196 và vẫn từ chối 210. V2 kém baseline 10 câu và kém đối chứng 7 câu. V3 đưa thêm mức câu nguồn, sửa đúng 14 nhưng làm sai 11 so với V2. Đọc lại giúp rõ rệt so với V1, còn so sánh với baseline cho kết quả chưa đủ thuyết phục.

| So sánh EM | Chỉ hệ đầu đúng | Chỉ hệ sau đúng | Chênh lệch (điểm %) | Khoảng 95% (điểm %) |
| --- | ---: | ---: | ---: | ---: |
| V2 so với baseline | 92 | 102 | −1,00 | −3,69 đến +1,79 |
| V2 so với văn bản cùng đoạn | 55 | 62 | −0,70 | −2,79 đến +1,50 |
| V3 so với V2 | 14 | 11 | +0,30 | −0,70 đến +1,30 |
| Hybrid so với baseline | 70 | 4 | +6,58 | +4,99 đến +8,28 |
| Hybrid so với baseline có điều kiện | 31 | 0 | +3,09 | +2,09 đến +4,19 |
| Hybrid so với V3 | 134 | 61 | +7,28 | +4,59 đến +9,87 |

### RQ3 · Mức tăng của Hybrid đến từ đâu?

**Thay đổi thứ hạng.** Top 4 thay đổi ở 149 ID. Trong 67 ca đổi tập tài liệu, 28 câu chuyển sang đúng và 1 sang sai. Trong 82 ca chỉ đổi thứ tự, 12 câu chuyển sang đúng và 4 sang sai. Tổng cộng baseline có điều kiện tăng ròng 35 câu. Kết quả cho thấy thứ tự trình bày cũng có thể ảnh hưởng đầu ra. Không thể giải thích toàn bộ chênh lệch bằng recall.

**Trả lời lại.** Hybrid giữ 780 đáp án của baseline có điều kiện. Ở 223 ca còn lại, 31 câu chuyển thành đúng, 66 thành sai và 126 vẫn từ chối. Bảng dưới phân theo nơi lấy đáp án cuối, đếm từ các ZIP theo ID. Ba mức được xét tuần tự nên tỷ lệ đúng giữa các hàng không phải so sánh trên cùng mẫu.

| Kết quả xử lý 223 ca | Số ca | Đúng | Sai có đáp án | Vẫn từ chối |
| --- | ---: | ---: | ---: | ---: |
| Trả lời từ bộ ba | 44 | 17 | 27 | 0 |
| Trả lời từ câu nguồn | 24 | 6 | 18 | 0 |
| Dùng đầu ra mức đoạn | 134 | 8 | 21 | 105 |
| Loại vì vượt bốn đoạn | 21 | 0 | 0 | 21 |
| **Tổng** | **223** | **31** | **66** | **126** |

Vì từ chối đã nhận 0 điểm, quy tắc chỉ thay từ chối không thể làm giảm EM so với baseline có điều kiện. Trong ứng dụng có chi phí trả lời sai, cần cân nhắc 66 câu sai phát sinh. So với baseline gốc, Hybrid có thể làm mất câu đúng do thay đổi thứ hạng. Thực tế 70 câu được sửa và 4 câu bị mất, tăng ròng 66.

### Khả năng khái quát

| Nhóm test | Số câu | EM baseline | EM Hybrid | F1 baseline | F1 Hybrid |
| --- | ---: | ---: | ---: | ---: | ---: |
| Một tiêu đề | 385 | 27,01% | 28,83% | 51,03% | 54,53% |
| Hai tiêu đề | 618 | 31,39% | 40,94% | 35,80% | 46,11% |
| Hai tiêu đề, không trùng train hoặc validation | 617 | 31,44% | 41,00% | 35,86% | 46,18% |
| Nhãn “đúng” | 248 | 35,89% | 54,84% | 35,89% | 54,84% |
| Nhãn “không” | 54 | 66,67% | 66,67% | 66,67% | 66,67% |
| Đáp án khác | 701 | 24,68% | 27,39% | 41,75% | 46,06% |

Trong 66 câu tăng ròng, 47 thuộc nhãn “đúng”, 19 thuộc nhóm khác và không tăng ròng ở nhãn “không”. Trên 302 câu nhị phân, Hybrid đúng 172, thấp hơn cách luôn đoán “đúng” với 248 câu. Phép kiểm tra lệch nhãn này chỉ có nghĩa trong nhóm nhị phân.

Mẫu validation 200 câu có 54% câu nhị phân và toàn bộ đều có hai tiêu đề. Test có khoảng 30% câu nhị phân, đồng thời chứa 385 câu chỉ có một tiêu đề. Cơ cấu mẫu khác nhau và việc chọn biến thể trên validation đều có thể góp phần vào chênh lệch giữa 49,5% và 36,29% EM. Không thể tách mức ảnh hưởng của từng nguyên nhân từ hai bảng điểm này.

## 5. Phân tích lỗi

Ưu tiên hai ca đầu trong thân bài. Các ca còn lại bổ sung cho phần phân tích thứ hạng và giới hạn đo lường. Mỗi ID viết tắt là tiền tố duy nhất trong [dự đoán test](../benchmark/results/test1003/test_scores.json). Đối chiếu câu chuẩn bằng `supporting_facts` trong [test.parquet](../data/VIMQA/test.parquet), xem từng lượt trong `rows.json` của ZIP. Đây là ví dụ minh họa chọn sau khi chấm, không dùng để ước lượng tần suất lỗi.

### A. Đọc đoạn khôi phục số lượng · `a2c06f07`

Câu hỏi Clark Gable ở mục 2 yêu cầu số giải Oscar. V1 lấy đúng hai đoạn ngay lượt đầu, giữ bộ ba *(Vivien Leigh, giành, giải Oscar)* nhưng mất con số. Baseline đọc bốn đoạn và từ chối. V1 và nhánh câu nguồn cũng từ chối. Đọc lại đúng hai đoạn của V1 cho đáp án **2**, được V2, V3 và Hybrid giữ lại. Ví dụ này cho thấy việc quay về văn bản có thể khôi phục thuộc tính đã mất. Số đoạn cũng thay đổi so với baseline nên chưa thể kết luận riêng việc giảm nhiễu là nguyên nhân.

### B. Đủ nguồn nhưng trả lời sai loại thực thể · `304e03d9`

Câu hỏi yêu cầu châu lục của quốc gia có sân vận động De Kuip. Câu 0 của *De Kuip* cho biết sân ở Rotterdam, Hà Lan. Câu 0 của *Hà Lan* xác định quốc gia thuộc Tây Âu. Cả hai nằm ở hai vị trí đầu. Đáp án chuẩn là **Châu Âu**. Baseline trả lời “Á Châu”, V3 trả lời “Hà Lan”. Hybrid giữ “Á Châu” vì không có tín hiệu từ chối. Ca này minh họa hai vấn đề khác nhau, một câu sai nội dung và một câu dừng ở thực thể trung gian.

### C. Đưa đúng đối tượng so sánh vào ngữ cảnh · `7fb190a6`

Câu hỏi so tuổi Patrick Vieira với Ian Rush. Top 4 cũ thiếu Ian Rush. Sau khi ưu tiên tiêu đề, hai đoạn đầu có năm sinh 1976 và 1961. Đáp án chuyển từ “không” sang “đúng”. Baseline có điều kiện đã trả lời đúng, Hybrid không cần gọi thêm nhánh bộ ba.

### D. Đảo thứ tự làm mất đáp án đúng · `df3922d8`

Câu hỏi xác nhận ngày sinh của Mary McDonnell trong *Donnie Darko*. Câu 1 của phim xác nhận diễn viên và câu 0 của tiểu sử xác nhận ngày 28/4/1952. Cùng bốn tài liệu, nhưng đưa *Donnie Darko* từ vị trí 4 lên 2 khiến đầu ra đổi từ “đúng” sang “không”. Hybrid giữ câu sai. Đây là phản ví dụ cho nhận định rằng đưa tiêu đề khớp lên trước luôn có lợi.

### E. Đúng nghĩa nhưng không khớp chuỗi · `83584efe`

*Pennyroyal Tea*, câu 1, dẫn tới album *In Utero*. Đoạn album, câu 0, ghi đây là album phòng thu thứ ba. Hybrid dự đoán “3”, nhãn là “ba”, EM và F1 đều bằng 0. Giữ nguyên điểm đã khóa. Có thể đề xuất đánh giá bổ sung bằng chuẩn hóa số trong nghiên cứu sau.

## 6. Giới hạn và hướng phát triển

| Quan sát | Thử nghiệm tiếp theo | Tiêu chí đánh giá |
| --- | --- | --- |
| Bộ ba có thể bỏ số lượng, thời điểm và phủ định | Bổ sung trường thuộc tính và câu nguồn ngắn, giữ nguyên đoạn truy xuất để đối chứng | Tỷ lệ giữ đúng thuộc tính và EM trên nhóm câu hỏi số, ngày tháng |
| Hybrid bỏ qua câu sai có vẻ dứt khoát, còn 66 câu trả lời sai sau khi thử lại | Kiểm tra kiểu đáp án và bằng chứng trước khi chấp nhận câu trả lời, chọn ngưỡng trên validation mới | Báo đồng thời độ chính xác trên câu đã trả lời, tỷ lệ trả lời và chi phí |
| 47/66 câu tăng ròng thuộc nhãn “đúng” | Tạo tập phát triển cân bằng, thử diễn đạt câu xác nhận khác “phải không” | Độ chính xác riêng từng nhãn và trung bình cân bằng |
| Giới hạn 10 ứng viên mỗi câu và 316 ca V1 dừng sớm khi thiếu tiêu đề | Thử điều kiện tiếp tục dựa trên bằng chứng còn thiếu, sau đó tách riêng thử nghiệm trên kho gộp | Recall, lấy đủ tiêu đề, EM và số lượt truy xuất |
| Thời gian Hybrid được tính lại từ nhiều bước | Chạy trực tiếp nhánh có dừng sớm, đo cùng phần cứng và cùng tập câu | Độ trễ trung vị, phân vị 95 và số lần gọi mô hình |

Các mục trên là hướng nghiên cứu tiếp. Không chọn lại cấu hình bằng điểm test hiện tại. Nếu tiếp tục tối ưu sau khi đã đọc ca test, cần một tập đánh giá độc lập cho kết luận mới.

## 7. Tái lập và nộp bài

### Tài liệu và mã cần dẫn

- [Wei và cộng sự, ACL 2026, CIRAG](https://aclanthology.org/2026.acl-long.1203/) cho ICI, ACMG và chưng cất quỹ đạo. [Le và cộng sự, LREC 2022, VIMQA](https://aclanthology.org/2022.lrec-1.700/) cho cách xây dựng dữ liệu. Dẫn riêng [bản phân phối VIMQA](https://huggingface.co/datasets/nguyenlab/vimqa).
- [Qwen2.5-3B-Instruct](https://huggingface.co/Qwen/Qwen2.5-3B-Instruct), [rank_bm25](https://github.com/dorianbrown/rank_bm25), [Transformers](https://github.com/huggingface/transformers), [Accelerate](https://github.com/huggingface/accelerate), [PyTorch](https://pytorch.org/) và [DuckDB](https://duckdb.org/). Ghi phiên bản từ trường `config` trong bảng điểm, không suy từ phiên bản mới nhất.
- Mã nhóm gồm [thành phần chung](../benchmark/baseline/shared.py), [notebook gốc](../benchmark/LM06_VIMQA.ipynb), [mã dựng notebook final](../benchmark/full.py), [cách ghép câu nguồn](../benchmark/v3.py), [hàm chấm](../benchmark/score.py). Nêu rõ sơ đồ do nhóm vẽ theo quy trình LM06 và bảng số liệu do nhóm tự chạy.

### Cách đối chiếu kết quả

Chạy từ gốc repo với Python 3.10 trở lên. Dùng DuckDB để đọc Parquet, NumPy và `rank-bm25==0.2.2` để kiểm tra truy xuất. Các lệnh này không gọi GPU. Dùng [hướng dẫn chấm lại test](../benchmark/results/test1003/README.md) để tái tạo bảng điểm từ ZIP trong thư mục mới.

```powershell
py -B -X utf8 benchmark/score.py benchmark/results/baseline_validation.zip benchmark/results/irag_validation.zip --out "$env:TEMP/lm06-check100.json"
py -B -X utf8 benchmark/score_ab.py
$r = "benchmark/results/validation200"
py -B -X utf8 benchmark/confirm/check_validation200.py "$r/TV2_validation200.zip" "$r/TV3_validation200.zip" --report "$r/scores.json"
py -B -X utf8 benchmark/score_v3.py
py -B -X utf8 benchmark/score_title.py
py -B -X utf8 benchmark/check_title_retrieval.py
```

Để dựng lại bốn notebook final ở máy, thay tên tài khoản Kaggle trong lệnh dưới. Mã chỉ tạo tệp. Khi cần tái lập trên GPU, mỗi phần 300 câu từng đặt giới hạn 105 phút và phần 103 câu đặt 45 phút. SHA-256 của JSON câu hỏi đã bỏ nhãn khi ghép đúng thứ tự là `8c281892c817950e29e63585abafa26fce2c0ff223fb06e73bd748a7644320a8`.

```powershell
foreach ($first in 1,4,7,10) {
    $last = [Math]::Min(11, $first + 2)
    py -B -X utf8 benchmark/full.py build test "$env:TEMP/lm06-final-$first" --first $first --last $last --owner megumi911 --v3 --with-hybrid
}
```

### Trạng thái bàn giao

| Hạng mục | Trạng thái |
| --- | --- |
| Lựa chọn dữ liệu, thử nghiệm phát triển, khóa cấu hình và chấm test | Hoàn tất. Giữ riêng điểm 100 câu, 200 câu, kiểm tra truy xuất 703 câu và test 1.003 câu. |
| Bản thảo và hình | Dùng mục 1–6 để viết tiếng Anh. Dựng lại sơ đồ cho vừa cột ACL. Đối chiếu mọi số với JSON và các ca với câu nguồn. |
| Gói tái lập | Nén phần dữ liệu VIMQA đã dùng, mã, notebook, hướng dẫn, cấu hình và kết quả cần để chấm lại. Loại khóa truy cập, cache, trọng số và log. Kiểm tra gói trên thư mục sạch rồi tải lên Google Drive. |
| PDF và liên kết | Bổ sung liên kết Drive có thể truy cập ở mục 9. Kiểm tra trích dẫn, chú thích bảng hình, giới hạn bốn trang và định dạng ACL nguyên bản trước khi nộp PDF. |

Mốc nội bộ của kế hoạch ban đầu là hoàn thiện hình và phân tích ngày 23–24/12, viết bản thảo 25–27/12, rà soát và đóng gói 28–30/12. Đây là lịch dự kiến của nhóm. Đợt benchmark đã hoàn tất sớm, còn bản thảo, gói Drive và PDF cần được xác nhận riêng.

# Báo cáo LM06

Bản thảo tiếng Anh theo [đề bài](../docs/Project_requirement.md). Bốn trang nội dung chính và một trang tài liệu tham khảo. Nguồn số liệu là [test_scores.json](../benchmark/results/test1003/test_scores.json). Xem [phân tích](../docs/REPORT_ANALYSIS.md) để đối chiếu số liệu và truy vết ví dụ.

| Tệp | Nội dung |
| --- | --- |
| [main.tex](main.tex) | Bản thảo, thông tin tác giả và hai bảng kết quả |
| [pipeline.tex](pipeline.tex) | Hình 1, sơ đồ chọn đáp án Hybrid |
| [intervals.tex](intervals.tex) | Hình 2, chênh lệch EM và khoảng bootstrap 95% |
| [availability.tex](availability.tex) | Mục 9, thông tin gói dữ liệu và mã |
| [references.bib](references.bib) | Tài liệu tham khảo |

## Biên dịch

Tại gốc repo, dùng XeLaTeX với BibTeX hoặc Tectonic. Nhóm đã kiểm tra Tectonic 0.17.0 và Times New Roman. Máy thiếu phông này cần TeX Gyre Termes có hỗ trợ tiếng Việt. Mẫu [acl.sty và acl_natbib.bst](https://github.com/acl-org/acl-style-files/tree/d5adc823ff0f80f98c80405ca0ab66c68e684409) lấy từ kho ACL chính thức, giữ nguyên định dạng.

```powershell
New-Item -ItemType Directory -Path dist -Force | Out-Null
tectonic --outdir dist report/main.tex
Move-Item -LiteralPath dist/main.pdf -Destination dist/LM06-Report.pdf -Force
```

Với Overleaf, tải các tệp trong thư mục này vào cùng một dự án và chọn XeLaTeX với `main.tex` làm tệp chính. Kiểm tra lại dấu tiếng Việt và số trang nếu môi trường phông chữ khác.

## Trước khi nộp

1. Tạo `dist/LM06-VIMQA.zip` theo [hướng dẫn](../README.md). Chỉ chia sẻ gói dành cho người chấm.
2. Tải ZIP lên Google Drive. Kiểm tra đường dẫn bằng tài khoản có quyền tương đương người chấm.
3. Trong [availability.tex](availability.tex), thay `\texttt{LM06-VIMQA.zip}` bằng `\href{URL}{\texttt{LM06-VIMQA.zip}}`, thay URL bằng liên kết thật. Biên dịch lại và mở liên kết trực tiếp trong PDF.
4. Đối chiếu tên, MSSV, hình, bảng, trích dẫn và giới hạn bốn trang trước khi nộp. Không đổi lề, cỡ chữ hoặc khoảng cách của mẫu để ép trang.

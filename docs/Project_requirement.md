I. Tổng quan
Sinh viên thực hiện đồ án theo hướng nghiên cứu – cài đặt – thực nghiệm – phân tích, không
yêu cầu tái hiện hoàn toàn bài báo/tài liệu được cung cấp trong cột Notes. Tài liệu này đóng
vai trò tài liệu tham khảo khởi đầu; sinh viên được khuyến khích tìm thêm các bài báo, mô
hình, mã nguồn và bộ dữ liệu liên quan. Cụ thể, các nội dung bắt buộc của đồ án như sau:
1. Mô tả bài toán: Sinh viên cần mô tả chi tiết bài toán mà nhóm thực hiện, giúp người đọc
hiểu rõ mục tiêu, đầu vào, đầu ra và bối cảnh của bài toán trước khi trình bày phương pháp
giải quyết. Nội dung cần bao gồm:
 Phát biểu bài toán: Trình bày bài toán cần giải quyết, mục tiêu và ý nghĩa của bài
toán.
 Phạm vi bài toán: Xác định rõ phạm vi thực hiện của đồ án, bao gồm những nội dung
nhóm tập trung giải quyết và, nếu cần, những nội dung nằm ngoài phạm vi.
 Đầu vào và đầu ra: Mô tả cụ thể dữ liệu đầu vào, kết quả đầu ra mong muốn và các
điều kiện/ràng buộc liên quan.
 Ví dụ minh họa: Cung cấp ít nhất một ví dụ cụ thể gồm đầu vào và đầu ra mong
muốn để làm rõ bài toán.
 Hình ảnh/sơ đồ minh họa: Sử dụng hình ảnh, sơ đồ, biểu đồ hoặc ví dụ trực quan phù
hợp để minh họa bài toán và giúp người đọc dễ hình dung cách bài toán được đặt ra.
Phần mô tả cần đủ chi tiết và có tính độc lập, sao cho người đọc có thể hiểu được bài toán và
phạm vi mà nhóm lựa chọn mà chưa cần đọc phần phương pháp hoặc tài liệu tham khảo.
2. Dữ liệu. Có thể sử dụng bộ dữ liệu/ngữ liệu được dùng trong tài liệu tham khảo hoặc các
bộ dữ liệu bên ngoài phù hợp với bài toán. Khuyến khích và có điểm cộng nếu nhóm xây
dựng/sử dụng dữ liệu tiếng Việt, dữ liệu liên quan đến Việt Nam, hoặc tái sử dụng/mở rộng
dữ liệu đã xây dựng trong đồ án giữa kỳ. Cần mô tả nguồn, quy mô, đặc điểm dữ liệu, cách
chia train/dev/test (nếu có), tiền xử lý và các vấn đề về chất lượng dữ liệu.
3. Mô hình/phương pháp. Có thể sử dụng mã nguồn có sẵn của tài liệu tham khảo, mã nguồn
từ các công trình tương tự, các thư viện/framework hiện có, hoặc tự cài đặt. Không yêu cầu
xây dựng mọi thành phần từ đầu. Tuy nhiên, nhóm phải hiểu và trình bày được phương
pháp, thiết kế thực nghiệm và những thay đổi so với hệ thống tham khảo. Nên có ít nhất một
baseline để so sánh.
4. Thực nghiệm và đánh giá. Xác định các độ đo tự động phổ biến của bài toán và sử dụng
các độ đo phù hợp để đánh giá. Khi cần, có thể bổ sung đánh giá thủ công hoặc sử dụng
LLM-as-a-judge, nhưng phải mô tả rõ tiêu chí và quy trình đánh giá.
5. Phân tích kết quả. Báo cáo phải có cả phân tích định lượng (so sánh độ đo, mô hình, cấu
hình, ablation nếu phù hợp) và phân tích định tính (phân tích ví dụ đúng/sai, error analysis,
trường hợp khó, hạn chế của phương pháp).
6. Hướng phát triển. Từ kết quả thực nghiệm, đề xuất các hướng cải tiến hoặc mở rộng có cơ
sở, chẳng hạn về dữ liệu, kiến trúc, huấn luyện, suy luận, đánh giá, khả năng áp dụng cho
tiếng Việt hoặc ứng dụng thực tế.
7. Tài liệu tham khảo
Đối với từng đề tài, tài liệu tham khảo chính là URL hoặc các URL nằm trong cột Notes
tương ứng của file. Ví dụ, LM01 tham khảo 2026.acl-long.33, LM02 2026.acl-long.557,
LM03 2026.acl-long.743, …; LM49 tham khảo 2026.eacl-long.257. Các tài liệu này không
được hiểu là đặc tả bắt buộc của đồ án: sinh viên có thể thay đổi dataset, model, kiến trúc
hoặc thiết lập thực nghiệm nếu giải thích được lựa chọn và vẫn giải quyết đúng bài toán của
đề tài.
II. Yêu cầu cho báo cáo
Báo cáo cuối kỳ được trình bày theo template ACL - Short Paper (Link:
https://github.com/acl-org/acl-style-files ). Nhóm cần sử dụng đúng định dạng của ACL
và không tự ý thay đổi font chữ, kích thước chữ, margin, khoảng cách hoặc các thiết lập
định dạng nhằm tăng số lượng nội dung.
1. Định dạng và độ dài
 Sử dụng ACL paper template và định dạng Short Paper.
 Báo cáo được viết bằng tiếng Anh.
 Phần nội dung chính: tối đa 4 trang.
 References không tính vào giới hạn 4 trang.
 Có thể bổ sung Appendix cho các nội dung hỗ trợ như prompt, ví dụ dữ liệu, kết
quả chi tiết hoặc thiết lập thực nghiệm. Không sử dụng Appendix để đưa các nội
dung quan trọng đáng lẽ phải xuất hiện trong phần chính của báo cáo.
 Báo cáo nộp dưới dạng PDF.
2. Cấu trúc báo cáo
Báo cáo nên có cấu trúc tương tự một bài báo nghiên cứu ngắn, bao gồm các nội dung
chính sau:
Abstract. Tóm tắt bài toán, phương pháp, dữ liệu, thực nghiệm và những kết quả chính
của đồ án.
1. Introduction. Giới thiệu bài toán, động lực, bối cảnh và mục tiêu của đồ án. Cuối
phần Introduction nên nêu rõ những nội dung chính mà nhóm đã thực hiện hoặc đóng
góp của đồ án.
2. Problem Description / Background. Mô tả chi tiết bài toán, bao gồm phạm vi, input,
output và ví dụ minh họa. Có thể sử dụng hình ảnh, bảng hoặc sơ đồ để giúp người đọc
hiểu rõ bài toán.
3. Related Work. Trình bày ngắn gọn các nghiên cứu/phương pháp liên quan trực tiếp
đến đề tài. Tài liệu được cung cấp trong cột Note là tài liệu tham khảo khởi đầu, không
bắt buộc nhóm phải thực hiện hoàn toàn theo tài liệu này.
4. Method. Mô tả phương pháp/mô hình được sử dụng trong đồ án. Cần trình bày đủ chi
tiết để người đọc hiểu được pipeline, các thành phần chính và sự khác biệt so với
baseline hoặc phương pháp tham khảo. Khuyến khích sử dụng sơ đồ kiến trúc.
Nhóm có thể sử dụng code có sẵn từ tài liệu tham khảo, các công trình tương tự, thư
viện/framework hiện có hoặc tự cài đặt. Cần trích dẫn và ghi rõ nguồn đối với code,
mô hình hoặc phương pháp được kế thừa.
5. Experimental Setup. Mô tả dữ liệu, cách xử lý dữ liệu, cách chia train/dev/test (nếu
có), các mô hình/baseline, thiết lập thực nghiệm và các độ đo đánh giá.
Có thể sử dụng dữ liệu trong tài liệu tham khảo hoặc dữ liệu bên ngoài. Khuyến khích
và có điểm cộng đối với dữ liệu tiếng Việt, dữ liệu liên quan đến Việt Nam hoặc dữ liệu
từ đồ án giữa kỳ.
Các độ đo cần phù hợp và là những độ đo tự động phổ biến của bài toán. Nếu sử dụng
human evaluation hoặc LLM-as-a-judge, cần mô tả rõ quy trình và tiêu chí đánh giá.
6. Results and Analysis. Đây là một trong những phần quan trọng nhất của báo cáo.
Không chỉ trình bày bảng kết quả mà cần phân tích và giải thích kết quả.
Phần này phải bao gồm:
 Phân tích định lượng: so sánh kết quả giữa các phương pháp/baseline, cấu hình
hoặc dữ liệu; có thể thực hiện ablation study nếu phù hợp.
 Phân tích định tính: phân tích các ví dụ cụ thể, trường hợp mô hình làm tốt,
trường hợp thất bại, error analysis và các trường hợp khó.
 Thảo luận nguyên nhân của các kết quả quan sát được thay vì chỉ mô tả số liệu.
7. Conclusion and Future Work. Tóm tắt những kết quả chính, hạn chế của đồ án và
đề xuất các hướng phát triển tiếp theo. Hướng phát triển cần xuất phát từ kết quả và
những vấn đề nhóm quan sát được trong quá trình thực nghiệm.
8. Summarization of the proposed method. Nếu các bạn có đề xuất phương pháp giải
quyết khác/tốt hơn so với tài liệu tham khảo, các bạn tóm tắt lại trong phần này.
9. Data, source code and notebook. Mã nguồn, dữ liệu được sử dụng trong đề tài được
nén, upload lên google drive và ghi đường link vào.
3. Tài liệu tham khảo và trích dẫn
Tất cả bài báo, bộ dữ liệu, mô hình, mã nguồn, thư viện và các nguồn được sử dụng cần
được trích dẫn đầy đủ.
Hình ảnh, bảng biểu hoặc kết quả lấy hoặc chỉnh sửa từ công trình khác phải ghi rõ
nguồn. Không được sao chép nội dung từ bài báo hoặc các nguồn khác mà không trích
dẫn.
Tài liệu trong cột Note của danh sách đề tài chỉ là tài liệu tham khảo, không phải đặc tả
bắt buộc của đồ án. Nhóm được phép lựa chọn phương pháp, dữ liệu hoặc thiết kế thực
nghiệm khác nếu phù hợp với bài toán.
4. Yêu cầu về nội dung
Báo cáo cần thể hiện được toàn bộ quá trình từ xác định bài toán → lựa chọn dữ liệu
và phương pháp → thiết kế thực nghiệm → đánh giá → phân tích kết quả → đề
xuất hướng phát triển.
Trọng tâm của báo cáo là thực nghiệm và phân tích, không phải chỉ tóm tắt tài liệu
tham khảo. Nhóm cần chứng minh được rằng mình hiểu bài toán, hiểu phương pháp
đang sử dụng, biết cách đánh giá kết quả và có khả năng phân tích những điểm mạnh,
điểm yếu của hệ thống.
Do giới hạn của ACL Short Paper, nội dung cần được trình bày cô đọng. Ưu tiên các
bảng kết quả, hình minh họa và phân tích có giá trị; tránh dành quá nhiều không gian để
mô tả kiến thức nền hoặc tóm tắt dài dòng các bài báo liên quan.
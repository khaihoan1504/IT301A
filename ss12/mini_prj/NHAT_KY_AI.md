# NHẬT KÝ DÙNG AI – MINI PROJECT VOLTGO STATION

## 1. Các cuộc trò chuyện với AI (Phần 2)

| STT | Công cụ | Link chia sẻ | Dùng cho mục nào |
|---|---|---|---|
| 1 | OpenAI Codex, cuộc trò chuyện hiện tại; ngày 15/12/2026 | Chưa có link chia sẻ được người dùng cung cấp; cần bổ sung link thật khi bàn giao | Đọc SRS DOCX; hoàn thiện FR-05–FR-11, menu, phản biện ai_thong_ke.py, kiểm thử và báo cáo số đo |

**Phạm vi hỗ trợ thực tế:** trong lần thực hiện này Codex cũng hỗ trợ viết ctdl.py, lich_sac.py và test_cua_toi.py theo yêu cầu hoàn thiện toàn mini project của người dùng. Vì vậy nhật ký không xác nhận Phần 1 là phần tự làm không có AI; nhãn AI-0 trong khung/SRS là quy định của đề, không phải mô tả nguồn gốc mã đã hoàn thiện. Họ tên/lớp được người dùng cung cấp: Phạm Công Khải Hoàn, HN-K25-CNTT5. Không tạo hoặc đoán link chia sẻ cuộc trò chuyện.

## 2. Giữ – sửa – loại bỏ (ai_thong_ke.py)

| Hàm | Quyết định (giữ / sửa / loại bỏ) | Dữ liệu thử chứng minh | Lý do |
|---|---|---|---|
| ai_tong_kwh | Giữ nguyên | Ba phiên 10,20,5 kWh với trạng thái xong,xong,dang_sac: kết quả 35; list rỗng: 0 | Đúng yêu cầu tổng mọi phiên, O(n), không thay input |
| ai_bo_phien_xong | Giữ mã gốc để phản biện; sửa bằng hàm riêng bo_phien_xong | Hai phiên xong liền nhau A,B rồi phiên đang sạc C: mã gốc trả [B,C], sửa input và trả cùng đối tượng; bản sửa trả list mới [C], input vẫn có A,B,C | remove khi đang duyệt bỏ sót phần tử và làm đổi dữ liệu, chi phí xấu nhất O(n²); bản sửa lọc một lượt O(n) |
| ai_dem_luot | Giữ để đối chiếu kết quả/lô nhỏ, không coi là giải pháp tốt cho báo cáo lớn | A,D,A,C,D trả [(A,2),(D,2),(C,1)] theo đúng lần xuất hiện đầu | Đúng kết quả nhưng O(nd), xấu nhất O(n²), do vừa dò danh sách kết quả vừa count toàn bộ đầu vào cho mỗi mã mới |

A=51K-111.11, B=51K-222.22, C=51K-333.33, D=30A-222.22. Không chỉnh sửa ba hàm ai_*; theo FR-11, chỉ viết bản sửa trong chỗ HOAN_THIEN của bo_phien_xong. Các dict ở đây là bản ghi phiên sạc theo SRS, không phải chỉ mục tra cứu nhanh bằng biển số; chương trình không dùng dict/set làm công cụ tra cứu nhanh.

## 3. Mã AI viết cho bạn ở Phần 2: một chỗ AI viết sai hoặc chưa đủ và cách bạn phát hiện

Chưa phát hiện lỗi trong phần mã mới qua các bộ kiểm tra đã chạy; không ghi các lỗi cố ý tạo cho mutation testing như thể đó là lỗi AI thực sự đã mắc. Những trường hợp biên sau được dùng để kiểm chứng và phát hiện cách cài chưa đủ nếu xuất hiện:

1. **Gọi xe khi chỉ có ưu tiên:** gọi liên tiếp 4 xe ưu tiên khi hàng thường rỗng vẫn phải phục vụ được; sau đó thêm một ưu tiên và một thường, xe thường phải được gọi trước vì bộ đếm đã vượt 3. Test này phát hiện cách chỉ so `_lien_tiep == 3` hoặc dừng phục vụ khi đủ 3 nhưng không có xe thường.
2. **Huỷ lịch và undo đúng vị trí:** A,B,C,D huỷ B rồi undo phải trở lại A,B,C,D, không thành A,C,D,B. Khi làm lại nhiều thao tác, chỉ pop một bản ghi redo; không gọi lại dat_lich/huy_lich làm xóa nhánh còn lại.
3. **Thao tác thất bại không xóa redo:** đặt A,B, undo B; đặt trùng A hoặc huỷ X không tồn tại phải giữ redo của B. Làm lại sau đó vẫn thêm được B.
4. **Biên bảng giá:** 0,10,11,30,31,35,200 kWh; với mặc định, 35 là 137500 và 200 là 880000. Bảng [(2,100),(3,250),(None,400)] và bảng chỉ [(None,7)] cũng được kiểm tra; không chỉ viết đúng riêng bảng 3 bậc mặc định.
5. **Các dòng phụ ở menu lịch:** lỗi biển số/đặt trùng không in thêm Lịch sạc; huỷ một biển số hợp lệ nhưng không có lịch phải in lỗi rồi vẫn in Lịch sạc. Menu in một lần, chữ/rỗng/11 đều báo lựa chọn không hợp lệ và tiếp tục.
6. **Phản biện mã có sẵn:** ai_bo_phien_xong thực sự sai với hai phiên xong liền nhau và vi phạm không sửa input. Bản sửa mới tạo list kết quả, không remove khỏi list đang duyệt; test so cả kết quả, identity của list và dữ liệu đầu vào.

Kết quả chạy trên Python 3.15.0 ngày 15/12/2026: **38/38 test đạt**, gồm 9 test công khai và 29 test bổ sung. Riêng Phần 1 có 19 hàm test, dùng assert/try-except theo C-06; 8/8 phiên bản lỗi cố ý trên bản sao tạm bị các test này phát hiện. Các lỗi cố ý gồm sai tail, peek làm mất phần tử, clear sai size, phục hồi sai vị trí và xử lý sai nhánh redo; mã làm việc không bị thay bởi các bản này.

Số đo chức năng 10, cấu hình máy và phân tích độ phức tạp được ghi trong PHAN_TICH.md. Mã DOCX nguồn, bộ test công khai, các hàm Có sẵn và các hàm ai_* được giữ nguyên để đối chiếu.

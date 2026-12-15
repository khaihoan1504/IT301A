# PHÂN TÍCH VÀ THIẾT KẾ – MINI PROJECT VOLTGO STATION

- **Họ tên:** Phạm Công Khải Hoàn
- **Lớp:** HN-K25-CNTT5
- **Link repository:** [IT301A – SS12 Mini Project](https://github.com/khaihoan1504/IT301A/tree/main/ss12/mini_prj). Theo lựa chọn của người dùng, bàn giao trong repo IT301A hiện tại.
- **Máy đo (CPU, hệ điều hành) và phiên bản Python:** Intel Core i5-6300U @ 2.40 GHz, Windows 10 build 19044, Python 3.15.0; đo ngày 15/12/2026.

Chương trình thực hiện FR-01–FR-11 trong `SRS_MiniProject01_IT301_VoltGo.docx`. Hàng chờ và stack dùng Node tự cài; không có dict/set làm chỉ mục tra cứu nhanh. Mã chỉ được hoàn thiện tại các vị trí `HOAN_THIEN`; giữ nguyên test công khai, các hàm Có sẵn và ba hàm `ai_*`.

## 1. Lựa chọn cấu trúc dữ liệu

| Chức năng | Cấu trúc đã chọn | Thao tác chính và Big-O | Lý do chọn | Phương án đã loại và vì sao |
|---|---|---|---|---|
| Hàng xe chờ (FR-01, FR-05) | Hai LinkedQueue có head, tail, _size | enqueue/dequeue/size O(1); kiểm tra xe trùng O(n) | Mỗi nhóm giữ FIFO, nối cuối/lấy đầu không duyệt lại | List pop(0) phải dời phần sau; deque thay thư viện tự cài không đáp ứng C-02 |
| Gọi xe luân phiên ưu tiên/thường (FR-06) | Hai queue và bộ đếm _lien_tiep | Kiểm tra hai đầu, lấy một xe, cập nhật bộ đếm O(1) | Sau 3 xe ưu tiên, gọi một xe thường nếu có; mỗi hàng vẫn FIFO | Trộn rồi sắp xếp cả hàng mỗi lượt tốn thêm chi phí và khó bảo đảm luân phiên |
| Xe rời hàng chờ (FR-07) | Duyệt Node bằng previous/current | roi_hang O(n), gỡ node đã tìm thấy O(1) | Xóa đúng đầu/giữa/cuối/duy nhất, cập nhật cả tail và _size | Dict/set để tìm nhanh bị C-03 cấm; chỉ biết node cũng vẫn cần liên kết đứng trước trong danh sách đơn |
| Lịch sạc có Hoàn tác, Làm lại (FR-03) | List ds_lich và hai LinkedStack | Đặt/huỷ tìm kiếm O(n); push/pop lịch sử O(1); hoàn tác huỷ chèn lại O(n) | LIFO khớp thứ tự thao tác; lưu vị trí khi huỷ để phục hồi đúng thứ tự | Chỉ giữ biển số không đủ phục hồi vị trí; một stack không giữ được riêng lịch sử đã làm và nhánh redo |
| Danh sách 5 xe vừa gọi (FR-06) | deque(maxlen=5) | append O(1), hiển thị tối đa 5 xe | Tự bỏ xe cũ nhất, mới nhất ở cuối | Tự xóa đầu list cũng được với 5 xe nhưng thêm thao tác quản lý không cần thiết |
| Tính tiền theo bậc (FR-08) | Bảng bậc có sẵn và đệ quy theo chỉ số | O(b) thời gian, O(b) stack với b bậc cần xét | Không vòng lặp, không sao chép lát cắt; hỗ trợ bậc cuối None và bảng giá khác | Nhân tất cả kWh với một đơn giá sai bậc; for/while/comprehension không được FR-08 cho phép |

### Hàng chờ và điều phối

Một xe đến được chuẩn hóa biển số, kiểm tra pin rồi dò cả hai hàng trước khi enqueue; lỗi không sửa hàng. Pin 0..19 vào ưu tiên, 20..100 vào thường. Khi hai hàng đều có xe và đã gọi ít nhất 3 xe ưu tiên liên tiếp, gọi một xe thường và đưa bộ đếm về 0; nếu chỉ còn ưu tiên thì tiếp tục gọi, không làm xe bị chờ vô hạn chỉ vì đủ 3 lượt.

Ví dụ ưu tiên U1..U5, thường T1,T2 cho thứ tự U1,U2,U3,T1,U4,U5,T2. Bộ đếm chỉ reset khi thật sự gọi xe thường; gọi khi cả hai hàng rỗng trả None và không thêm gì vào gan_day. Biển số rời hàng hoặc đã được gọi có thể nhập lại; biển số còn ở bất kỳ hàng nào đều bị từ chối là trùng.

Bất biến LinkedQueue: _size bằng số node từ head, tail là node cuối và tail.next=None; rỗng thì head=tail=None. roi_hang chỉ bỏ node đầu tiên có giá trị cần tìm. LinkedStack giữ đỉnh ở head, push/pop chỉ đổi liên kết đầu và _size; clear bỏ head và đặt _size về 0, không tự duyệt từng phần tử.

### Lịch sạc và hai stack lịch sử

Thao tác đặt lưu tuple `("dat", bien_so)`; huỷ lưu `("huy", bien_so, vi_tri_cu)`. Hoàn tác đặt bỏ phần tử vừa đặt ở cuối; hoàn tác huỷ insert biển số về đúng vị trí đã lưu, không append vào cuối. Làm lại thao tác ngược lại và chuyển bản ghi về _lich_su, giữ các thao tác redo còn lại.

Chỉ một thao tác mới **thành công** mới clear _lam_lai. Đặt trùng hoặc huỷ biển số không có không tạo bản ghi mới và không làm mất redo. hoan_tac/lam_lai tự cập nhật list, không gọi lại dat_lich/huy_lich vì các hàm đó sẽ xóa nhánh redo.

### Tính tiền và menu

Bảng mặc định tính 10 kWh đầu ×3500, 20 kWh kế ×4000, phần còn lại ×4500. Với 35 kWh: 35000+80000+22500=137500; với 0 kWh hàm thư viện trả 0. Hàm đệ quy giữ chỉ số bậc để không cắt/sao chép bảng, xử lý đúng bảng giá hợp lệ có bậc cuối None; giao diện chỉ nhận kWh nguyên 1..200 theo SRS.

MENU in một lần; mỗi lượt hỏi lựa chọn 0..10, xử lý rồi in dòng trống. Hàm nghiệp vụ không input/print; ValueError được giao diện thêm tiền tố `Lỗi: `. Chức năng 5–8 in thêm lịch sau thao tác, kể cả không có gì để undo/redo hoặc huỷ không có lịch; riêng lỗi biển số và đặt trùng không in thêm lịch. Không có lưu file, cơ sở dữ liệu hay thanh toán thật ngoài phạm vi SRS.

## 2. Độ phức tạp các phương thức

| Phương thức | Big-O (xấu nhất) | Lý do (một câu) |
|---|---|---|
| LinkedQueue.enqueue | O(1) | Có tail nên nối trực tiếp một Node mới, không duyệt |
| LinkedQueue.dequeue | O(1) | Dời head, sửa tail nếu lấy hết và giảm _size |
| LinkedQueue.roi_hang | O(n) | Duyệt tới node cần bỏ, xấu nhất không có phải xét hết |
| LinkedStack.push/pop/peek/size/clear | O(1) thao tác cấu trúc | Chỉ đọc/gán head và _size, không có vòng lặp |
| LichSac.dat_lich | O(n) | Kiểm tra trùng trong list trước khi thêm |
| LichSac.huy_lich | O(n) | Tìm vị trí và dồn phần tử sau vị trí bị pop |
| LichSac.hoan_tac (thao tác huỷ) | O(n) | insert về vị trí cũ có thể dời cả phần sau của list |
| LichSac.lam_lai | O(n) | Xấu nhất làm lại huỷ ở giữa list, phải dồn phần tử |
| TramSac.xe_den | O(n) | Kiểm tra trùng trên tổng n xe trong hai hàng, sau đó enqueue O(1) |
| TramSac.goi_xe | O(1) | Chỉ xét hai hàng, bộ đếm, lấy một đầu hàng và append deque giới hạn 5 |
| tien_sac | O(b) | Mỗi bậc cần dùng được xét một lần bằng đệ quy theo chỉ số |

n là số phần tử của danh sách đang thao tác, b là số bậc giá cần xét. Các cận cấu trúc theo mô hình CTDL trong SRS, không tách riêng chi phí bộ quản lý bộ nhớ Python. Lịch giữ O(n+h) bộ nhớ cho n biển số và h bản ghi lịch sử/redo; hàng chờ giữ O(n) Node, các thao tác con trỏ dùng O(1) biến phụ.

## 3. Số đo hiệu năng (chức năng 10 trên máy của bạn)

```text
n | list.pop(0) (ms) | LinkedQueue (ms) | deque (ms)
20000 | 46.2 | 12.1 | 2.1
40000 | 182.2 | 8.6 | 2.8
80000 | 913.6 | 22.7 | 3.7
```

Đây là kết quả thực tế từ chức năng 10, mỗi cách đo đúng một lượt bằng timeit(number=1), dựng dữ liệu nằm ngoài phần tính giờ và làm tròn 1 chữ số thập phân. Khi n gấp đôi, list tăng x3.94 rồi x5.01; LinkedQueue tăng x0.71 rồi x2.64; deque tăng x1.33 rồi x1.32. Phép đo một lượt có nhiễu tải máy/cấp phát nên không bắt buộc mọi tỉ lệ đúng 4 hoặc 2. Về thuật toán, lấy hết list phải dời n(n−1)/2 tham chiếu, còn hai loại queue chỉ lấy đầu n lần nên tổng lần xử lý tuyến tính. VoltGo dùng LinkedQueue cho FR-01 theo yêu cầu tự cài và deque(maxlen=5) cho lịch sử xe vừa gọi; deque thư viện cũng là đối chứng hiệu năng thực tế tốt khi không bắt buộc tự cài.

## 4. Phân tích mã do AI sinh (ai_thong_ke.py)

| Hàm | Đúng/Sai với yêu cầu | Big-O | Giải thích |
|---|---|---|---|
| ai_tong_kwh | Đúng | O(n) thời gian, O(1) biến phụ | Cộng kwh mọi phiên, không phụ thuộc trạng thái và không sửa đầu vào |
| ai_bo_phien_xong | Sai | O(n²) xấu nhất, O(1) biến phụ ngoài list bị sửa | remove ngay khi duyệt vừa bỏ sót hai phiên xong liền nhau vừa sửa input và trả lại chính list đó |
| ai_dem_luot | Đúng kết quả, chậm khi nhiều biển số khác nhau | O(nd), xấu nhất O(n²); O(d) bộ nhớ với d biển số khác nhau | Mỗi lượt dựng/dò list biển số đã có; mỗi biển số mới lại count toàn bộ input; vẫn giữ đúng thứ tự xuất hiện đầu |

Dữ liệu phản biện gồm A=51K-111.11 (10 kWh,xong), B=51K-222.22 (20 kWh,xong), C=51K-333.33 (5 kWh,dang_sac). ai_tong_kwh trả 35, đúng yêu cầu tổng mọi phiên. ai_bo_phien_xong trên một bản list sao chép trả [B,C], còn sót B và làm input đổi từ 3 xuống 2 phần tử; kết quả `is` input là True. bo_phien_xong trả list mới [C], giữ nguyên cả 3 phần tử của input, thời gian O(n), bộ nhớ kết quả O(r) với r phiên chưa xong; không cần sao chép sâu các dict vì hàm chỉ đọc chúng.

Với các biển số A,D,A,C,D (D=30A-222.22), ai_dem_luot trả [(A,2),(D,2),(C,1)], đúng số lượt và thứ tự đầu tiên. Giữ mã ai_* nguyên trạng để đối chiếu; chỉ dùng bản sửa bo_phien_xong cho chức năng lọc và ghi quyết định chi tiết trong NHAT_KY_AI.md.

## 5. Kiểm thử và các ràng buộc đã đối chiếu

Chạy `python -m pytest -q` trong voltgo_station bằng Python 3.15.0 đạt **38 passed**: 9 test công khai và 29 test trong test_cua_toi.py. Trong đó có **19 hàm test riêng cho FR-01–FR-03**, vượt mức tối thiểu 6 của FR-04; ngoại lệ được kiểm tra bằng assert và try/except, không dùng pytest.raises.

Các test phủ rỗng/một node, lấy hết rồi thêm lại, rời hàng đầu/giữa/cuối/duy nhất, giá trị trùng chỉ bỏ lần đầu, size/tail, stack clear và peek không pop; lịch đặt trùng/huỷ không có không mất redo, nhiều lần undo/redo và thao tác mới thành công xóa nhánh redo. Phần ứng dụng phủ pin 0/19/20/100, xe trùng hai hàng, FIFO và quy tắc ưu tiên, 5 xe gần nhất, bảng giá tùy chọn, phiên xong liền nhau không sửa input và menu có dữ liệu sai.

Trên bản sao tạm ngoài mã nộp, đã tạo 8 lỗi cố ý và chạy riêng 19 test Phần 1; **8/8 bản lỗi đều bị phát hiện**:

| Bản lỗi cố ý | Số test Phần 1 phát hiện |
|---|---|
| dequeue quên đưa tail về None khi hết | 2 |
| roi_hang quên sửa tail khi bỏ cuối | 2 |
| stack.peek lại pop phần tử | 1 |
| stack.clear quên reset _size | 1 |
| hoàn tác huỷ append thay vì chèn lại vị trí cũ | 4 |
| đặt mới không xóa redo | 1 |
| làm lại tự xóa các thao tác redo còn lại | 1 |
| huỷ không có lịch lại xóa redo | 1 |

Các bản lỗi chỉ dùng để đánh giá test, không sửa mã làm việc. DOCX nguồn, test_cong_khai.py, mọi hàm Có sẵn và ba hàm ai_* được giữ nguyên. Phạm vi hỗ trợ AI thực tế được khai báo trong NHAT_KY_AI.md, không dùng nhãn AI-0 của đề như một xác nhận rằng các phần đó không có hỗ trợ AI.

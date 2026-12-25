# Phân tích và thiết kế danh sách chờ nâng hạng Vietnam Airlines

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| 1. Xem danh sách ưu tiên | Chọn `1`, lấy dữ liệu trong danh sách chờ | Các dòng như `1. VN1003 Chi \| Bạch kim \| 150000 điểm \| 07:20` | Hạng so bằng số thứ tự. Cùng hạng xét điểm giảm, giờ tăng rồi mã tăng. Hàm trả list mới, giữ nguyên thứ tự đăng ký trong nguồn. Hàng trống in `Danh sách chờ đang trống` |
| 2. Thêm hành khách | Năm chuỗi gồm mã, tên, hạng, điểm và giờ | Thêm tuple `(mã, tên, hạng chuẩn, điểm nguyên, giờ chuẩn)` vào cuối, in `Đã thêm <mã>` | Kiểm tra lần lượt mã, trùng mã, tên, hạng, điểm, giờ. Lệnh sai in `Lỗi: <thông báo>` và giữ nguyên danh sách |
| 3. Cấp ghế | Chuỗi số ghế k | In `Được nâng hạng:`, các hành khách được chọn theo ưu tiên, rồi `Còn <n> hành khách chờ` | k không phải số nguyên hoặc ngoài khoảng báo `Lỗi: Số ghế phải từ 1 đến <n>`. Hàng trống báo `Lỗi: Danh sách chờ đang trống`. Người còn lại giữ thứ tự đăng ký |
| 4. Thoát | Chọn `4` | `Tạm biệt!` | Lựa chọn ngoài menu in `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 4.` |

Thông báo của chức năng thêm theo đúng thứ tự kiểm tra gồm `Mã hành khách phải có dạng VN và 4 chữ số`, `Hành khách đã trong danh sách chờ: <mã>`, `Tên hành khách không được để trống`, `Hạng thẻ phải là một trong: Bạch kim, Vàng, Titan, Bạc, Thường`, `Điểm tích lũy phải là số nguyên từ 0 đến 10000000`, `Giờ check-in phải có dạng HH:MM`.

`check_tier` bỏ khoảng trắng thừa và so sánh không phân biệt hoa thường. Ví dụ `"  BẠCH   kim "` thành `"Bạch kim"`. Điểm hợp lệ trong khoảng 0 đến 10.000.000, giờ có đúng hai chữ số ở mỗi phần, từ 00:00 đến 23:59. Mã được bỏ khoảng trắng hai đầu và chuyển sang chữ hoa trước khi kiểm tra trùng.

## 2. Luồng chương trình

1. Tạo danh sách mẫu theo thứ tự đăng ký bằng `make_waitlist()`.
2. Lặp menu. Khi xem, gọi `priority_list` rồi in list kết quả, giữ nguyên nguồn.
3. Khi thêm, kiểm tra dữ liệu theo đúng thứ tự. Chỉ thêm sau khi tất cả dữ liệu hợp lệ để lỗi ở bất kỳ bước nào đều giữ trạng thái cũ.
4. Khi cấp ghế, kiểm tra danh sách trống trước, sau đó kiểm tra k. Xếp ưu tiên một lần và lấy k người đầu. Lưu mã được chọn vào `set`, lọc nguồn theo thứ tự cũ để bỏ đúng những người đã được cấp ghế.
5. Menu bắt `ValueError` để in lỗi rồi nhận lệnh tiếp theo. Chọn `4` thì kết thúc.

## 3. Khóa tuple, chạy tay

Khóa của mỗi hành khách là `(TIER_RANK[hạng], -điểm, giờ, mã)`. `sorted` xếp tăng dần theo từng phần từ trái sang phải. Hạng tốt hơn có số thứ tự nhỏ hơn, điểm lớn hơn có số đối nhỏ hơn. Giờ và mã giữ chiều tăng dần.

| Mã | Khóa tuple |
|---|---|
| VN1001 | `(3, -52000, "06:40", "VN1001")` |
| VN1002 | `(1, -88000, "06:55", "VN1002")` |
| VN1003 | `(0, -150000, "07:20", "VN1003")` |
| VN1004 | `(1, -88000, "06:30", "VN1004")` |
| VN1005 | `(2, -61000, "06:10", "VN1005")` |
| VN1006 | `(4, 0, "06:05", "VN1006")` |
| VN1007 | `(1, -120000, "07:05", "VN1007")` |

VN1003 đứng đầu vì hạng Bạch kim có số thứ tự 0. Trong nhóm Vàng, VN1007 có nhiều điểm nhất, sau đó VN1004 đứng trước VN1002 vì check-in sớm hơn. Các nhóm tiếp theo lần lượt là Titan, Bạc, Thường.

Thứ tự cuối là `VN1003, VN1007, VN1004, VN1002, VN1005, VN1001, VN1006`.

Nếu thêm VN1008 cùng Vàng, 88.000 điểm, 06:30, thứ tự nhóm đó trở thành `VN1007, VN1004, VN1008, VN1002`. VN1004 và VN1008 bằng ba tiêu chí đầu nên so mã.

## 4. Hai cách làm sai và kết quả sai

Nếu thay phần hạng bằng tên chuỗi, dùng khóa `(hạng, -điểm, giờ, mã)`, kết quả chạy thật trên dữ liệu mẫu là `VN1001, VN1003, VN1006, VN1005, VN1007, VN1004, VN1002`. Bạc đứng trước Bạch kim, Thường đứng trước Titan và Vàng, trái với thứ tự nghiệp vụ.

Nếu dùng khóa `(TIER_RANK[hạng], điểm, giờ)` kèm `reverse=True`, kết quả chạy thật là `VN1006, VN1001, VN1005, VN1007, VN1002, VN1004, VN1003`. Số hạng lớn lên trước nên Thường đứng đầu, còn trong nhóm bằng điểm, VN1002 lúc 06:55 đứng trước VN1004 lúc 06:30. Đảo cả khóa làm sai cả hạng và chiều giờ.

Khóa đúng cần quy định chiều riêng cho từng phần. Chỉ điểm được đổi dấu, giờ và mã vẫn tăng dần.

## 5. Big-O

Gọi n là số hành khách và k là số ghế cấp. Với độ dài các trường được xem là cố định, `priority_list` tạo khóa cho n người rồi xếp, có thời gian xấu nhất O(n log n), bộ nhớ phụ O(n). Python có thể tận dụng các đoạn đã xếp và đạt O(n) thời gian trên đầu vào thuận lợi.

`TIER_RANK` là `dict`, tra theo hạng có thời gian O(1) trung bình. Bảng này chỉ có 5 khóa, nên chi phí tra rất nhỏ và giữ nguyên khi n tăng. `check_tier` chỉ duyệt 5 hạng để chuẩn hóa, thời gian phụ thuộc vào độ dài chuỗi nhập.

`upgrade` có một lần xếp O(n log n), tạo tập k mã O(k) trung bình rồi lọc n người O(n) trung bình. Tổng thời gian là O(n log n), bộ nhớ phụ O(n). Gán qua `waitlist[:]` cập nhật chính list đang được quản lý, còn bước lọc giữ thứ tự đăng ký của những người chưa được chọn.

`add_passenger` kiểm tra trùng bằng một lượt duyệt nên O(n) xấu nhất. Lệnh bị từ chối giữ nguyên danh sách. Bộ kiểm tra của đề đạt 4/4 mục, gồm xếp 30.000 hành khách dưới giới hạn 2 giây và chạy menu với dữ liệu sai.

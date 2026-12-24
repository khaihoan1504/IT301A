# Phân tích và thiết kế hàng chờ pha chế

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| 1. Xem hàng chờ | Chọn `1`, lấy các đơn từ `orders` | Các dòng như `1. 08:05 \| CH101 \| Cà phê sữa đá`, xếp theo giờ rồi theo mã | Đơn đặt sớm nhưng nhận muộn vẫn đứng trước. Cùng giờ so mã tăng dần. Hàng trống in `Không có đơn chờ`. Thứ tự của list gốc được giữ nguyên |
| 2. Nhận đơn | Ba chuỗi mã đơn, giờ đặt, tên món | Chuẩn hóa mã sang chữ hoa, bỏ khoảng trắng hai đầu, thêm tuple vào cuối hàng và in `Đã nhận <mã>` | Mã sai báo `Lỗi: Mã đơn phải có dạng CH và 3 chữ số`. Mã trùng báo `Lỗi: Mã đơn đã có: <mã>`. Giờ sai báo `Lỗi: Giờ đặt phải có dạng HH:MM từ 07:00 đến 22:00`. Món rỗng báo `Lỗi: Tên món không được để trống`. Lệnh sai giữ nguyên hàng chờ |
| 3. Pha xong đơn sớm nhất | Chọn `3` | Xóa đơn đầu theo thứ tự pha và in `Mời nhận <mã>: <món> (đặt lúc <giờ>)` | Hàng trống báo `Lỗi: Không có đơn chờ` |
| 4. Đo hai cách xếp | Chọn `4`, chạy lần lượt với 1.000, 2.000, 4.000 dòng | Bảng thời gian Insertion, Selection và số byte của list chép | Dữ liệu dựng ngoài phần tính giờ. Hai cách dùng chung đầu vào, mỗi cách tự xếp trên bản chép |
| 5. Thoát | Chọn `5` | `Còn <n> đơn chờ. Tạm biệt!` | Chọn ngoài menu in `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.` |

## 2. Luồng chương trình

1. Tạo hàng chờ mẫu bằng `make_orders()` rồi lặp menu.
2. Xem hàng bằng `insertion_view`. Mỗi đơn có khóa `(giờ, mã)` để so sánh hai tiêu chí. Giờ được kiểm tra đúng `HH:MM`, nên so sánh chuỗi giờ cũng đúng thứ tự thời gian.
3. Nhận đơn bằng `add_order`. Kiểm tra dạng mã, mã trùng, giờ và tên món trước khi thêm vào hàng.
4. Pha xong bằng `serve`. Lấy đơn đầu trong kết quả Insertion rồi xóa đơn tương ứng ở hàng gốc.
5. Đo bằng `bench`. Tạo hàng đã xếp, đưa năm đơn cuối lên đầu rồi đo hai cách trên cùng dữ liệu. Các kích thước lớn dùng dữ liệu giả có mã lặp ở nhóm giờ khác nhau, vì dạng mã CH và ba chữ số chỉ có 1.000 mã. Đơn nhận qua menu vẫn kiểm tra trùng.
6. Menu bắt `ValueError` để in thông báo lỗi và tiếp tục nhận lệnh. Khi chọn thoát, trả về khỏi `main`.

## 3. Số phép so sánh trên hàng gần xếp

Gọi `n` là số dòng và `I` là số cặp đứng ngược thứ tự cần xếp. Chỉ đếm so sánh giữa khóa của hai đơn.

Insertion giữ phần đầu đã xếp, chèn mỗi đơn vào vị trí đúng. Mỗi cặp ngược thứ tự tạo một lần dịch sang phải. Tổng số so sánh vào khoảng `I + n - 1`, nên thời gian là O(n + I). Hàng đã xếp chỉ cần `n - 1` so sánh. Khi chỉ vài đơn lệch, `I` nhỏ và hàm nhanh hơn rõ so với Selection.

Trong dữ liệu đo, năm đơn muộn ở đầu đều đứng trước `n - 5` đơn sớm hơn. Vì vậy `I = 5(n - 5)`. Với `n >= 6`, bản Insertion này dùng `6n - 27` so sánh khóa, tăng tuyến tính theo n.

Selection luôn duyệt hết đoạn còn lại để chọn đơn nhỏ nhất. Số so sánh là `n(n - 1)/2`, dù đầu vào đã gần xếp xong. Khi n gấp đôi, số so sánh gần gấp bốn.

| n | So sánh Insertion trên dữ liệu đo | So sánh Selection |
|---:|---:|---:|
| 1.000 | 5.973 | 499.500 |
| 2.000 | 11.973 | 1.999.000 |
| 4.000 | 23.973 | 7.998.000 |

## 4. Bảng số đo trên máy của bạn

| n | Insertion (ms) | Selection (ms) | bản chép (byte) |
|---|---|---|---|
| 1.000 | 0,4740 | 37,9488 | 8.056 |
| 2.000 | 0,9659 | 155,7391 | 16.056 |
| 4.000 | 1,9580 | 621,0710 | 32.056 |

Máy đo dùng CPython 3.15.2 64-bit, Windows 11 Pro, AMD Ryzen 5 7500F. Dùng `timeit.repeat`, mỗi lượt gọi một lần, đo ba lượt và lấy thời gian nhỏ nhất. Thời gian bao gồm bước chép list trong mỗi hàm xếp.

Khi n tăng từ 1.000 lên 2.000 và từ 2.000 lên 4.000, Insertion tăng khoảng 2,04 và 2,03 lần. Selection tăng khoảng 4,10 và 3,99 lần. Kết quả phù hợp với số phép so sánh ở trên, nên chọn Insertion cho chức năng xem hàng.

## 5. Bộ nhớ phụ

Mỗi hàm tạo một list chép, nên cần O(n) bộ nhớ phụ. `sys.getsizeof` ở đây đo đối tượng list cùng các ô chứa tham chiếu đến đơn. Các tuple và chuỗi được dùng chung với dữ liệu đầu vào.

Trên máy đo, kích thước list chép là `56 + 8n` byte. Khi n gấp đôi, phần chứa tham chiếu cũng gấp đôi. Các tuple đơn hàng giữ nguyên trong lúc xếp, nên sao chép list ngoài là đủ cho các hàm xem hàng.

Có thể xếp tại chỗ khi chương trình được phép thay đổi thứ tự list gốc, chỉ cần một bản thứ tự và cần tiết kiệm bộ nhớ. Với chức năng xem của bài này, dùng bản chép đáp ứng yêu cầu giữ nguyên hàng chờ theo thứ tự nhận.

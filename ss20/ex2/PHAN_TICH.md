# Phân tích và thiết kế hàng chờ hoàn hàng Lazada

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| 1. Xem hàng chờ | Chọn `1` | In từng yêu cầu theo giải pháp đang dùng, dạng `1. RT1006 \| VIP \| chờ 4 ngày \| 300k` | VIP trước, chờ lâu trước, giá trị lớn trước, mã nhỏ trước. Hàm xếp trả list mới. Hàng trống in `Không còn yêu cầu nào` |
| 2. Thêm yêu cầu | Bốn chuỗi mã, VIP, số ngày, giá trị nghìn đồng | Chuẩn hóa rồi thêm tuple vào cuối hàng, in `Đã thêm <mã>` | Kiểm tra theo thứ tự mã, trùng mã, VIP, ngày, giá trị. Lệnh sai in `Lỗi: <thông báo>` và giữ nguyên hàng |
| 3. Xử lý k yêu cầu | Chuỗi số lượng k | In `Đã xử lý:`, list được chọn theo ưu tiên và `Còn <n> yêu cầu` | Hàng trống báo `Lỗi: Không còn yêu cầu nào`. k sai báo `Lỗi: Số yêu cầu phải từ 1 đến <n>`. Người còn lại giữ thứ tự gửi |
| 4. Chọn giải pháp | Chuỗi `1` hoặc `2`, bỏ khoảng trắng hai đầu | `Đang dùng giải pháp <số>` | Giá trị khác báo `Lỗi: Giải pháp phải là 1 hoặc 2`. Lựa chọn đang dùng giữ nguyên nếu nhập sai |
| 5. Đo | Chọn `5`, chạy 5.000, 10.000 và 20.000 yêu cầu giả | Bảng thời gian hai giải pháp tính bằng ms | Hai cách dùng chung dữ liệu ở mỗi kích thước. Dữ liệu được tạo ngoài phần tính giờ |
| 6. Thoát | Chọn `6` | `Tạm biệt!` | Lựa chọn ngoài menu in `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 6.` |

Các thông báo khi thêm theo thứ tự là `Mã yêu cầu phải có dạng RT và 4 chữ số`, `Mã yêu cầu đã có: <mã>`, `Khách VIP phải nhập c hoặc k`, `Số ngày chờ phải từ 0 đến 60`, `Giá trị đơn phải từ 1 đến 100000 (nghìn đồng)`. Mã được chuyển sang chữ hoa, VIP nhận `c` hoặc `k` không phân biệt hoa thường và được lưu dưới dạng `bool`.

## 2. Luồng chương trình

1. Tạo hàng chờ mẫu theo thứ tự gửi, đặt hàm xếp ban đầu là `rank_v1` qua `choose("1")`.
2. Khi xem, gọi hàm xếp đang chọn và in list trả về.
3. Khi thêm, kiểm tra lần lượt các trường. Chỉ cập nhật hàng sau khi mọi trường hợp lệ.
4. Khi xử lý, kiểm tra hàng trống rồi kiểm tra k. Xếp hàng, lấy k dòng đầu, dùng tập mã được chọn để lọc nguồn theo thứ tự ban đầu.
5. Khi đổi giải pháp, `choose` xác thực lựa chọn và trả hàm tương ứng. Chỉ gán hàm mới khi lời gọi này thành công.
6. Khi đo, tạo dữ liệu bằng `make_fake_queue` với hạt giống 8. Đo riêng hai cách trên cùng dữ liệu.
7. Menu bắt `ValueError` để in lỗi rồi lặp lại. Chọn `6` thì kết thúc.

## 3. Hai giải pháp: ý tưởng, hình, mã giả

Giải pháp 1 dùng Merge sort. Chia hàng làm hai nửa, xếp đệ quy rồi trộn. `comes_first` xét bằng các lệnh `if` theo thứ tự VIP, ngày chờ, giá trị đơn và mã.

```text
comes_first(x, y)
    nếu VIP khác nhau, trả về x là VIP
    nếu số ngày khác nhau, trả về x có nhiều ngày hơn
    nếu giá trị khác nhau, trả về x có giá trị lớn hơn
    trả về mã x nhỏ hơn hoặc bằng mã y

rank_v1(hàng)
    nếu có tối đa một dòng, trả bản chép
    chia làm hai nửa và xếp từng nửa bằng rank_v1
    khi hai nửa còn dữ liệu
        lấy đầu bên trái nếu comes_first(trái, phải)
        ngược lại lấy đầu bên phải
    nối phần còn lại và trả list mới
```

Dấu `<=` ở tiêu chí mã khiến dòng bên trái được lấy trước khi cả bốn tiêu chí bằng nhau. Vì nửa trái vốn xuất hiện trước nửa phải trong nguồn, cách trộn giữ tính ổn định.

Với sáu yêu cầu mẫu, quá trình chia và trộn có thể biểu diễn bằng mã như sau.

```text
[RT1001, RT1002, RT1003, RT1004, RT1005, RT1006]
             /                             \
[RT1001, RT1002, RT1003]       [RT1004, RT1005, RT1006]
             |                             |
[RT1002, RT1003, RT1001]       [RT1006, RT1004, RT1005]
             \                             /
     [RT1006, RT1002, RT1004, RT1005, RT1003, RT1001]
```

Giải pháp 2 gọi một lần `sorted` với khóa `(not r[1], -r[2], -r[3], r[0])`. Trong Python, `False` đứng trước `True`. Với khách VIP, `r[1]` là `True`, nên `not r[1]` thành `False` và đưa khách đó lên trước. Đổi dấu ngày và giá trị để giá trị lớn đứng trước, còn mã giữ chiều tăng dần.

```text
rank_v2(hàng)
    tạo khóa cho mỗi dòng theo VIP, ngày, giá trị và mã
    gọi sorted một lần với khóa trên
    trả list kết quả
```

| Yêu cầu mẫu | Khóa tuple |
|---|---|
| RT1001 | `(True, -5, -450, "RT1001")` |
| RT1002 | `(False, -2, -1200, "RT1002")` |
| RT1003 | `(True, -5, -980, "RT1003")` |
| RT1004 | `(False, -2, -1200, "RT1004")` |
| RT1005 | `(True, -7, -150, "RT1005")` |
| RT1006 | `(False, -4, -300, "RT1006")` |

Xếp các khóa tăng dần cho cùng kết quả `RT1006, RT1002, RT1004, RT1005, RT1003, RT1001`. RT1002 và RT1004 bằng ba tiêu chí đầu, nên RT1002 đứng trước do mã nhỏ hơn.

## 4. So sánh 5 tiêu chí và số đo

| Tiêu chí | Giải pháp 1 | Giải pháp 2 |
|---|---|---|
| Tốc độ | O(n log n). Đo 20.000 yêu cầu mất 34,4786 ms | Xấu nhất O(n log n). Đo 20.000 yêu cầu mất 7,0783 ms, khoảng 4,87 lần nhanh hơn trong phép đo |
| Bộ nhớ | O(n) bộ nhớ phụ cực đại cho list và O(log n) ngăn xếp đệ quy | O(n) cho list kết quả, khóa và bộ nhớ hỗ trợ xếp |
| Độ dễ đọc | Cần đọc bộ so sánh và bước trộn để kiểm tra thứ tự | Một khóa tuple biểu diễn đủ bốn tiêu chí |
| Dễ bảo trì khi thêm luật | Các nhánh `if` thuận tiện cho luật cần nhiều điều kiện. Cần giữ bộ so sánh nhất quán và ổn định | Dễ thêm tiêu chí có thể biểu diễn bằng một giá trị khóa. Có thể viết hàm tạo khóa riêng khi biểu thức dài |
| Phù hợp bối cảnh | Hợp mục tiêu học Merge sort và các luật so sánh cần tùy biến | Hợp hàng chờ với bốn tiêu chí hiện tại, code ngắn và số đo thấp hơn |

Đo trên CPython 3.15.2 64-bit, Windows 11 Pro, AMD Ryzen 5 7500F. Dùng `random.Random(8)` và hàm `make_fake_queue` có sẵn. Mỗi cách được đo bằng `timeit.repeat`, mỗi lượt một lần gọi, lặp ba lượt và lấy thời gian nhỏ nhất. Dữ liệu giả được tạo trước khi tính giờ, bước sao chép trong hàm xếp vẫn được tính.

| n | Giải pháp 1 (ms) | Giải pháp 2 (ms) |
|---:|---:|---:|
| 5.000 | 7,0772 | 1,4166 |
| 10.000 | 15,6082 | 3,2167 |
| 20.000 | 34,4786 | 7,0783 |

Hai cách có cùng bậc thời gian nhưng khác chi phí thực hiện. Merge sort tự viết chạy vòng lặp, gọi hàm so sánh và cấp phát các list ở mức Python. `sorted` sử dụng phần xếp được triển khai trong mã C của CPython và tính khóa một lần cho mỗi dòng, nên thường nhanh hơn. Cùng O(n log n) vẫn có thể khác nhau nhiều về thời gian đo.

## 5. Lựa chọn

Với bộ tiêu chí hiện tại, chọn giải pháp 2 khi triển khai thực tế vì khóa dễ kiểm tra và đo nhanh hơn. Chương trình vẫn bắt đầu bằng giải pháp 1 theo yêu cầu đề và cho phép đổi ở menu.

`process` xếp một lần O(n log n), tạo tập k mã O(k) trung bình rồi lọc hàng O(n) trung bình. Tổng thời gian O(n log n), bộ nhớ phụ O(n). Các lệnh sai dừng trước khi cập nhật nguồn. `add_request` dò mã trùng O(n) xấu nhất, còn `choose` chọn giữa hai hàm trong O(1).

Bộ kiểm tra đạt 5/5 mục, gồm đối chiếu hai cách trên 200 hàng chờ ngẫu nhiên, list rỗng và một phần tử, thứ tự người còn lại, xếp 20.000 yêu cầu trong 3 giây và kịch bản menu có dữ liệu sai.

# Phân tích và thiết kế tốc độ bốc dỡ Gemadept

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| 1. Xem hàng chờ | Chọn `1` | Mỗi dòng `<mã> \| <số lượng> container` theo thứ tự cập bến | Hàng trống có 0 dòng tàu |
| 2. Thêm tàu | Chuỗi mã và chuỗi số container | Chuẩn hóa mã, thêm tuple vào cuối rồi in `Đã thêm <mã>` | Mã sai báo `Lỗi: Mã tàu phải có dạng GMD và 2 chữ số`. Mã trùng báo `Lỗi: Mã tàu đã có: <mã>`. Số container sai báo `Lỗi: Số container phải là số nguyên từ 1 đến 5000` |
| 3. Chọn giải pháp | Chuỗi `1` hoặc `2`, bỏ khoảng trắng hai đầu | `Đang dùng giải pháp <g>` | Lựa chọn khác báo `Lỗi: Giải pháp phải là 1 hoặc 2`, giữ cách đang dùng |
| 4. Tìm tốc độ | Chuỗi số giờ cho phép T, nhận số nguyên từ 1 đến 10.000 ở menu | Giờ từng tàu, dòng `Tốc độ nhỏ nhất: <s> container/giờ, tổng <h>/<T> giờ` và số lần kiểm tra của giải pháp | Chuỗi giờ sai báo `Lỗi: Số giờ phải là số nguyên từ 1 đến 10000`. Hàng trống báo `Lỗi: Chưa có tàu nào`. T < n báo `Lỗi: Không thể xong <n> tàu trong <T> giờ`. T = n cho tốc độ bằng số container lớn nhất |
| 5. Đo | Chọn `5`, tạo 100, 200, 400 tàu giả, T = 3n | Bảng ms và số lần gọi `hours_needed` của hai giải pháp | Hai cách dùng chung hàng chờ ở mỗi kích thước, dữ liệu dựng trước khi đo |
| 6. Thoát | Chọn `6` | `Tạm biệt!` | Lựa chọn ngoài menu in `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 6.` |

Hai hàm tìm tốc độ nhận list tuple `(mã: str, container: int)` và `hours: int`, trả tuple `(speed: int, checks: int)`. Các phép tìm giữ nguyên hàng chờ. `checks` đếm đúng số lời gọi `hours_needed` bên trong lần tìm, gồm cả lần tìm thấy đáp án. Việc tính lại tổng giờ để in ở menu nằm ngoài bộ đếm của hàm tìm.

## 2. Luồng chương trình

1. Tạo hàng mẫu bằng `make_ships`, đặt giải pháp ban đầu là `2`.
2. Lặp menu để xem, thêm hoặc chọn cách tìm. Chỉ thêm tàu sau khi mã, trùng mã và số container đã hợp lệ.
3. Khi tìm, gọi `check_hours` cho chuỗi nhập, rồi gọi giải pháp đang dùng. Mỗi giải pháp kiểm tra hàng trống và T < n trước khi lặp.
4. In số giờ từng tàu bằng phép chia làm tròn lên, tổng thời gian và số lần kiểm tra nhận từ hàm tìm.
5. Khi đo, tạo hàng giả từ hạt giống 20, đặt T = 3n rồi chạy hai cách trên cùng dữ liệu.
6. Menu bắt `ValueError` để in thông báo rồi tiếp tục. Chọn `6` thì kết thúc.

## 3. Hai giải pháp: ý tưởng, tính đơn điệu, mã giả

Gọi M là số container lớn nhất của một tàu. Với một tàu có c container, số giờ là `(c + s - 1) // s`, tương đương `ceil(c / s)`. Tăng s làm số giờ giảm hoặc giữ nguyên, nên tổng giờ cũng không tăng. Các tốc độ không kịp nằm trước các tốc độ kịp.

| Tốc độ s trên dữ liệu mẫu | Tổng giờ |
|---:|---:|
| 1 | 1.620 |
| 50 | 35 |
| 76 | 24 |
| 89 | 21 |
| 90 | 20 |
| 91 | 19 |
| 100 | 19 |
| 152 | 13 |
| 305 | 8 |
| 610 | 5 |

Đoạn tìm là `[1, M]`. Tốc độ phải là số nguyên dương. Khi s = M, mọi tàu cần đúng một giờ, nên tổng là n và chắc chắn kịp nếu T >= n. Nếu T < n thì tăng tốc cũng không thể xong, cần báo lỗi trước.

Giải pháp 1 thử lần lượt. Tốc độ đầu tiên kịp là đáp án vì mọi tốc độ nhỏ hơn đã được thử và đều không kịp.

```text
kiểm tra có tàu và T ít nhất bằng số tàu
s ← 1, checks ← 0
lặp
    tăng checks
    nếu hours_needed(tàu, s) <= T thì trả (s, checks)
    tăng s thêm 1
```

Giải pháp 2 dùng tìm nhị phân trên đáp án. Nếu tốc độ giữa đã kịp, lưu nó và tìm tốc độ nhỏ hơn. Nếu chưa kịp, bỏ toàn bộ các tốc độ không lớn hơn nó.

```text
kiểm tra có tàu và T ít nhất bằng số tàu
low ← 1, high ← M, best ← M, checks ← 0
khi low <= high
    middle ← (low + high) // 2
    tăng checks
    nếu hours_needed(tàu, middle) <= T
        best ← middle
        high ← middle - 1
    ngược lại
        low ← middle + 1
trả (best, checks)
```

## 4. Giải pháp 2: bất biến, chạy tay 20 giờ

`best` luôn là một tốc độ biết chắc có thể kịp. Ban đầu best bằng M, đã được bảo đảm từ điều kiện T >= n. Mọi tốc độ nhỏ hơn low đã được xác định không kịp. Đáp án nhỏ nhất còn nằm trong đoạn `[low, high]` hoặc chính là best.

Nếu middle kịp, mọi tốc độ lớn hơn nó cũng kịp, nên chỉ cần tìm bên trái để có đáp án nhỏ hơn. Nếu middle không kịp, mọi tốc độ nhỏ hơn nó cũng không kịp, nên đặt low = middle + 1. Mỗi bước đều thu nhỏ đoạn. Khi đoạn rỗng, best là tốc độ nhỏ nhất.

Với dữ liệu mẫu, M = 610, T = 20, best khởi tạo bằng 610.

| Lượt | low | high | middle | Tổng giờ | Cập nhật |
|---:|---:|---:|---:|---:|---|
| 1 | 1 | 610 | 305 | 8 | best = 305, high = 304 |
| 2 | 1 | 304 | 152 | 13 | best = 152, high = 151 |
| 3 | 1 | 151 | 76 | 24 | low = 77 |
| 4 | 77 | 151 | 114 | 16 | best = 114, high = 113 |
| 5 | 77 | 113 | 95 | 19 | best = 95, high = 94 |
| 6 | 77 | 94 | 85 | 22 | low = 86 |
| 7 | 86 | 94 | 90 | 20 | best = 90, high = 89 |
| 8 | 86 | 89 | 87 | 22 | low = 88 |
| 9 | 88 | 89 | 88 | 21 | low = 89 |
| 10 | 89 | 89 | 89 | 21 | low = 90, dừng vì low > high |

Kết quả `(90, 10)`. Các tàu lần lượt cần 4, 2, 7, 1, 6 giờ, tổng 20 giờ. Tốc độ 89 cần 21 giờ nên 90 đúng là nhỏ nhất. Giải pháp 1 trả `(90, 90)` do thử đủ từ 1 đến 90.

## 5. So sánh 5 tiêu chí và số đo

| Tiêu chí | Giải pháp 1 | Giải pháp 2 |
|---|---|---|
| Tốc độ | O(n × s*) với s* là đáp án, xấu nhất O(nM) | O(n log M), gồm bước tìm M trong O(n) và mỗi lần kiểm tra O(n) |
| Bộ nhớ | O(1) ngoài list đầu vào | O(1) ngoài list đầu vào, tìm lặp bằng chỉ số và các biến số |
| Độ dễ đọc | Dễ theo dõi vì thử các số liên tiếp | Cần hiểu tính đơn điệu và cách cập nhật hai cận |
| Dễ bảo trì | Dễ sửa phép kiểm tra nhưng tốn thời gian khi miền tốc độ lớn | Phải giữ quy tắc kịp là đơn điệu và bảo đảm cận trên luôn khả thi |
| Phù hợp bối cảnh | Hợp dữ liệu nhỏ hoặc làm cách đối chiếu | Hợp cao điểm với nhiều tàu, đạt bài kiểm tra 100.000 tàu trong 3 giây |

Đo trên CPython 3.15.2 64-bit, Windows 11 Pro, AMD Ryzen 5 7500F. Dùng `fake_ships` có sẵn với `random.Random(20)`, mỗi tàu có từ 1 đến 5.000 container. Dữ liệu được dựng trước khi đo, T = 3n. Mỗi cách được chạy ba lượt bằng `timeit.repeat`, mỗi lượt một lần gọi, lấy thời gian nhỏ nhất. Số kiểm tra là số lời gọi trong một lần chạy của từng giải pháp.

| n | Giải pháp 1 (ms) | Giải pháp 2 (ms) | Kiểm tra 1 | Kiểm tra 2 |
|---:|---:|---:|---:|---:|
| 100 | 3,6115 | 0,0891 | 894 | 13 |
| 200 | 7,3897 | 0,1013 | 934 | 12 |
| 400 | 16,0701 | 0,2029 | 962 | 12 |

Với M <= 5.000, tìm nhị phân có tối đa `floor(log2(5000)) + 1 = 13` lần kiểm tra. Cả hai cách đều duyệt các tàu trong mỗi lần tính giờ, nhưng số lần duyệt của giải pháp 2 thấp hơn rõ. Các số đo bao gồm toàn bộ lời gọi hàm tìm, gồm bước xác nhận khả thi và tìm M nếu có.

## 6. Lựa chọn

Chọn giải pháp 2 làm mặc định vì số lần kiểm tra tăng theo log M. Khi n tăng, chi phí chính là một số ít lượt duyệt tàu. Giải pháp 1 được giữ để đối chiếu kết quả và minh họa cách thử đáp án tuần tự.

Bộ kiểm tra đạt 5/5 mục, gồm tính nhỏ nhất, T bằng số tàu, thời gian rất dư, hàng trống, trường hợp không thể, hai cách cùng đáp án trên 300 bộ ngẫu nhiên, 100.000 tàu dưới 3 giây và kịch bản menu có dữ liệu sai. Các hàm tìm giữ nguyên dữ liệu tàu.

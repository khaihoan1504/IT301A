# Phân tích và thiết kế tài xế gần nhất Ahamove

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| 1. Tìm k tài xế | Chuỗi số lượng k | `Giải pháp 2: AH205 (120 m), AH202 (650 m), AH204 (650 m)` với dữ liệu mẫu và k bằng 3 | Cùng khoảng cách so mã tăng dần. k không phải số nguyên, nhỏ hơn 1 hoặc vượt `min(10, số tài xế)` báo `Lỗi: Số tài xế phải từ 1 đến <m>`. Danh sách gốc giữ nguyên |
| 2. Thêm tài xế | Chuỗi mã và khoảng cách | Chuẩn hóa mã sang chữ hoa, thêm `[mã, mét]` rồi in `Đã thêm <mã>` | Mã sai báo `Lỗi: Mã tài xế phải có dạng AH và 3 chữ số`. Mã trùng báo `Lỗi: Tài xế đã có: <mã>`. Khoảng cách sai báo `Lỗi: Khoảng cách phải là số nguyên từ 0 đến 20000` |
| 3. Chọn giải pháp | Chuỗi `1` hoặc `2` | `Đang dùng giải pháp <số>` và dùng cách này ở những lần tìm sau | Giá trị khác báo `Lỗi: Giải pháp phải là 1 hoặc 2`. Giữ lựa chọn đang dùng nếu nhập sai |
| 4. Đo | Chọn `4`, dùng 1.000, 2.000, 4.000 dòng, k bằng 5 | Bảng thời gian hai giải pháp | Cùng dữ liệu ngẫu nhiên với hạt giống 8, dựng dữ liệu trước khi tính giờ |
| 5. Thoát | Chọn `5` | `Tạm biệt!` | Lựa chọn ngoài menu in `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.` |

## 2. Luồng chương trình

1. Tạo danh sách mẫu và đặt giải pháp đang dùng là `2`.
2. Lặp menu. Nếu tìm tài xế, gọi `check_k` rồi tìm theo giải pháp đã chọn, định dạng các kết quả theo thứ tự gần trước.
3. Nếu thêm tài xế, kiểm tra mã, trùng mã, khoảng cách rồi mới cập nhật list. Khoảng cách bằng 0 được chấp nhận.
4. Nếu đổi giải pháp, xác nhận lựa chọn là `1` hoặc `2` trước khi lưu.
5. Nếu đo, tạo từng bộ dữ liệu một lần và đo hai cách trên cùng bộ đó. Bộ đo có mã lặp để tạo được hàng nghìn dòng. Chức năng thêm thực tế vẫn kiểm tra mã duy nhất.
6. `ValueError` được menu bắt và in để người dùng nhập lại. Chọn `5` thì kết thúc.

## 3. Hai giải pháp: ý tưởng, hình, mã giả

Mỗi tài xế có khóa so sánh `(khoảng cách, mã)`. Ví dụ `(650, "AH202")` đứng trước `(650, "AH204")`. Cả hai hàm tạo list mới và chép từng dòng hai phần tử trước khi xếp.

Giải pháp 1 dùng Insertion sort để xếp toàn bộ rồi lấy k dòng đầu. Phần đầu đã xếp được mở rộng bằng cách chèn từng tài xế vào đúng vị trí.

```text
kiểm tra k
chép danh sách cùng từng dòng tài xế
với mỗi vị trí từ 1 đến n - 1
    lưu tài xế hiện tại
    dịch các tài xế phía trước có khóa lớn hơn sang phải
    chèn tài xế hiện tại vào vị trí trống
trả k dòng đầu
```

Trong bảng chạy tay dưới đây, chỉ ghi mã để gọn. Khoảng cách của mỗi mã giữ theo dữ liệu mẫu.

| Lượt Insertion | Danh sách làm việc |
|---|---|
| Ban đầu | `AH201, AH202, AH203, AH204, AH205, AH206` |
| Chèn AH202 | `AH202, AH201, AH203, AH204, AH205, AH206` |
| Chèn AH203 | `AH202, AH201, AH203, AH204, AH205, AH206` |
| Chèn AH204 | `AH202, AH204, AH201, AH203, AH205, AH206` |
| Chèn AH205 | `AH205, AH202, AH204, AH201, AH203, AH206` |
| Chèn AH206 | `AH205, AH202, AH204, AH206, AH201, AH203` |

Giải pháp 2 chỉ thực hiện k lượt chọn trực tiếp. Mỗi lượt tìm tài xế gần nhất trong đoạn chưa chọn rồi đưa về đầu đoạn đó. Sau k lượt, k vị trí đầu đã đúng thứ tự và có thể trả ngay.

```text
kiểm tra k
chép danh sách cùng từng dòng tài xế
với start từ 0 đến k - 1
    đặt smallest bằng start
    duyệt các vị trí phía sau start
        nếu khóa đang xét nhỏ hơn khóa tại smallest
            cập nhật smallest
    đổi chỗ dòng start và smallest
trả k dòng đầu
```

| Lượt chọn, k = 3 | Danh sách làm việc |
|---|---|
| Ban đầu | `AH201, AH202, AH203, AH204, AH205, AH206` |
| 1 | `AH205, AH202, AH203, AH204, AH201, AH206` |
| 2 | `AH205, AH202, AH203, AH204, AH201, AH206` |
| 3 | `AH205, AH202, AH204, AH203, AH201, AH206` |

Hai cách trả `[["AH205", 120], ["AH202", 650], ["AH204", 650]]`. Trong giải pháp 2, các tài xế sau ba vị trí đầu có thể vẫn chưa được xếp.

## 4. Số phép so sánh theo n và k

Giải pháp 1 xếp toàn bộ bằng Insertion. Tốt nhất có `n - 1` so sánh khóa khi đầu vào đã xếp, xấu nhất có `n(n - 1)/2` so sánh khi thứ tự đảo ngược. Với dữ liệu ngẫu nhiên, số lần so sánh và dịch tăng theo O(n²). Tham số k chỉ quyết định số dòng được lấy sau khi xếp.

Giải pháp 2 có số so sánh chính xác là `(n - 1) + (n - 2) + ... + (n - k) = k(2n - k - 1)/2`. Với k bằng 5, có `5n - 15` so sánh. Với n bằng 6 và k bằng 3 như ví dụ, ba lượt lần lượt so sánh 5, 4, 3 lần, tổng là 12.

## 5. So sánh 5 tiêu chí và số đo

| Tiêu chí | Giải pháp 1 | Giải pháp 2 |
|---|---|---|
| Thời gian | Tốt nhất O(n), xấu nhất O(n²) để xếp toàn bộ | O(nk), bao gồm chép dữ liệu. Khi k cố định và nhỏ, thời gian là O(n) |
| Bộ nhớ phụ | O(n) cho danh sách làm việc và các dòng chép | O(n) cho danh sách làm việc và các dòng chép |
| Kết quả đo ở 4.000 tài xế, k = 5 | 284,4951 ms | 1,6358 ms |
| Dễ đọc, dễ bảo trì | Insertion sort đầy đủ, dễ xem thứ tự của toàn bộ danh sách | Chọn từng tài xế gần nhất, dừng sau k lượt. Cần hiểu vì sao k vị trí đầu đã đủ |
| Phù hợp bối cảnh | Có ích khi cần toàn bộ thứ tự hoặc đầu vào gần xếp xong | Phù hợp k nhỏ, nhiều tài xế và tìm thường xuyên. Đạt bài kiểm tra 50.000 tài xế trong 1 giây |

Máy đo dùng CPython 3.15.2 64-bit, Windows 11 Pro, AMD Ryzen 5 7500F. Mỗi hàm đo ba lượt bằng `timeit.repeat`, lấy thời gian nhỏ nhất. Danh sách giả được sinh bằng `random.Random(8)`, khoảng cách nguyên từ 0 đến 20.000, dùng chung cho hai cách.

| n | Giải pháp 1 (ms) | Giải pháp 2 (ms) |
|---:|---:|---:|
| 1.000 | 16,2469 | 0,3938 |
| 2.000 | 67,0701 | 0,8084 |
| 4.000 | 284,4951 | 1,6358 |

## 6. Lựa chọn

Chọn giải pháp 2 làm mặc định vì k của bài chỉ từ 1 đến 10. Với k bằng 5, mỗi lần tăng n gấp đôi, thời gian đo của giải pháp 2 tăng khoảng hai lần. Giải pháp 1 phải xếp toàn bộ nên tốn thêm thời gian khi dữ liệu ngẫu nhiên tăng lên.

Nếu cần cả thứ tự tài xế, muốn lấy nhiều giá trị k từ cùng một danh sách đã xếp, hoặc dữ liệu đã gần đúng thứ tự, giải pháp 1 có thể phù hợp hơn. Khi k gần n, giải pháp 2 cũng mất O(n²). Trong CLI này, trường hợp k gần n chỉ xảy ra với danh sách nhỏ vì giới hạn k là 10.

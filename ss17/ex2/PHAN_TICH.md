# Đề xuất và phân tích giải pháp giá tham chiếu

## 1. Input / Output

| Hàm | Đầu vào (kiểu dữ liệu) | Trả về khi hợp lệ | Trả về trong các bẫy |
|---|---|---|---|
| `kth_cheapest_v1` | `prices: list[int]`, `k: int`, với `1 <= k <= len(prices)` | Giá thấp thứ `k`, kiểu `int` | Tính giá trùng theo từng món. Ví dụ k bằng 2 và 3 đều có thể trả `99`. Hàm dùng bản sao để giữ nguyên `prices` |
| `kth_cheapest_v2` | Cùng đầu vào và điều kiện với giải pháp 1 | Cùng giá thấp thứ `k` | Xử lý giá trùng và giữ nguyên dữ liệu giống giải pháp 1. Với k nhỏ, chỉ tìm đủ k vị trí đầu |
| `reference_line` | `prices: list[int]`, `k: int` | Chuỗi như `Giá thấp thứ 3: 99 nghìn` | Danh sách rỗng trả `Không có sản phẩm` trước khi xét k. Nếu k âm, bằng 0 hoặc vượt số món, trả `k phải từ 1 đến <n>`. Hàm giữ nguyên dữ liệu và dùng giải pháp 2 để đáp ứng giới hạn thời gian |

Hai hàm tìm giá nhận k hợp lệ theo điều kiện của đề. Phần hiển thị kiểm tra danh mục rỗng và k ngoài khoảng trước khi gọi hàm tìm giá.

## 2. Giải pháp 1: ý tưởng, minh họa, giải thuật từng bước

Sao chép danh sách giá rồi dùng Bubble sort để xếp toàn bộ từ nhỏ đến lớn. Mỗi lượt đưa giá lớn nhất của đoạn chưa xếp về cuối đoạn đó. Sau khi xếp xong, trả phần tử ở vị trí `k - 1`.

Ví dụ, danh sách `[259, 99, 149, 389, 129, 99, 459, 75, 199]` trở thành `[75, 99, 99, 129, 149, 199, 259, 389, 459]`. Với k bằng 3, lấy phần tử chỉ số 2 là `99`.

B1. Tạo `working = list(prices)`.

B2. Đặt cuối đoạn chưa xếp lần lượt từ chỉ số `n - 1` về `1`.

B3. Trong mỗi đoạn, so sánh các cặp kề nhau. Nếu giá bên trái lớn hơn, đổi chỗ hai giá.

B4. Trả `working[k - 1]` sau khi hoàn tất các lượt.

## 3. Giải pháp 2: ý tưởng, minh họa, giải thuật từng bước

Sao chép danh sách, rồi dùng cách chọn trực tiếp để đặt lần lượt k giá nhỏ nhất vào đầu danh sách. Ở lượt thứ i, tìm giá nhỏ nhất trong phần còn lại và đổi với giá ở vị trí i. Sau k lượt, giá cần tìm nằm ở vị trí `k - 1`.

Trong ví dụ, lượt 1 đưa `75` lên đầu, lượt 2 giữ `99` ở vị trí thứ hai, lượt 3 đưa giá `99` còn lại vào vị trí thứ ba. Những giá bằng nhau vẫn nằm ở hai vị trí riêng, nên đều được tính.

B1. Tạo `working = list(prices)`.

B2. Với `start` từ `0` đến `k - 1`, giả sử giá nhỏ nhất của đoạn còn lại nằm ở `start`.

B3. Duyệt các vị trí sau `start`. Nếu gặp giá nhỏ hơn giá đang chọn, cập nhật chỉ số của giá nhỏ nhất.

B4. Đổi giá nhỏ nhất vừa tìm được với giá tại `start`.

B5. Sau k lượt, trả `working[k - 1]`.

## 4. Số phép so sánh và số đo

Chỉ đếm so sánh giữa hai giá, không tính kiểm tra chỉ số của vòng lặp.

- Giải pháp 1 quét các đoạn dài giảm dần, nên luôn có `C1 = (n - 1) + (n - 2) + … + 1 = n(n - 1)/2` phép so sánh.
- Giải pháp 2 có `C2 = (n - 1) + (n - 2) + … + (n - k) = k(2n - k - 1)/2` phép so sánh. Khi k bằng 3, công thức thành `3n - 6`.

Sinh dữ liệu bằng `random.Random(13)`, dùng liên tiếp cùng một bộ sinh cho ba kích thước. Mỗi giá là một số nguyên ngẫu nhiên trong đoạn từ 10 đến 9.000. Đếm bằng biến `comparisons` khi so sánh các đối tượng `CountedPrice`. Phần đo thời gian chạy riêng trên các số nguyên thông thường với `timeit.repeat`, ba lần mỗi hàm, lấy lượt nhanh nhất.

| n | Giải pháp 1 (đếm) | Giải pháp 2 (đếm) | Giải pháp 1 (ms) | Giải pháp 2 (ms) |
|---|---|---|---|---|
| 1.000 | 499.500 | 2.994 | 13,1011 | 0,0472 |
| 2.000 | 1.999.000 | 5.994 | 60,6731 | 0,0956 |
| 4.000 | 7.998.000 | 11.994 | 268,0659 | 0,1891 |

Máy đo dùng CPython 3.15.2, Windows 11 Pro, AMD Ryzen 5 7500F. Số phép so sánh đếm được khớp cả hai công thức.

Có thể chạy lại đoạn sau trong thư mục `ss17/ex2`. Lớp dùng để đếm kế thừa `int`, nên các hàm vẫn chạy theo cùng cách như khi xử lý giá thông thường.

```python
import random
import timeit
from gia_tham_chieu import kth_cheapest_v1, kth_cheapest_v2


class CountedPrice(int):
    comparisons = 0

    def __lt__(self, other):
        CountedPrice.comparisons += 1
        return int.__lt__(self, other)

    def __gt__(self, other):
        CountedPrice.comparisons += 1
        return int.__gt__(self, other)


rng = random.Random(13)
for n in (1000, 2000, 4000):
    prices = [rng.randint(10, 9000) for _ in range(n)]
    for algorithm in (kth_cheapest_v1, kth_cheapest_v2):
        counted_prices = [CountedPrice(price) for price in prices]
        CountedPrice.comparisons = 0
        algorithm(counted_prices, 3)
        comparisons = CountedPrice.comparisons
        times = timeit.repeat(lambda: algorithm(prices, 3), repeat=3, number=1)
        best_time = times[0]
        for elapsed in times:
            if elapsed < best_time:
                best_time = elapsed
        print(n, algorithm.__name__, comparisons, best_time * 1000)
```

## 5. So sánh theo 5 tiêu chí

| Tiêu chí | Giải pháp 1 | Giải pháp 2 |
|---|---|---|
| Thời gian (Big-O) | O(n²) do xếp toàn bộ bằng Bubble sort. Bản này thực hiện đủ các lượt trên mọi đầu vào | O(nk), tính cả O(n) để sao chép. Nếu k cố định bằng 3 thì O(n) |
| Bộ nhớ phụ (Big-O) | O(n) cho bản sao danh sách | O(n) cho bản sao danh sách |
| Kết quả đo | 4.000 giá cần 7.998.000 phép so sánh và 268,0659 ms | 4.000 giá với k bằng 3 cần 11.994 phép so sánh và 0,1891 ms |
| Dễ đọc, dễ bảo trì | Hai vòng lặp và đổi các phần tử kề nhau. Dễ xem quá trình xếp | Hai vòng lặp, một biến giữ vị trí giá nhỏ nhất. Cần hiểu vì sao dừng sau k lượt là đủ |
| Phù hợp bối cảnh | Hợp để minh họa cách xếp và đối chiếu kết quả với dữ liệu nhỏ | Hợp với k nhỏ và được gọi nhiều lần. Bài thử 5.000 giá, gọi 100 lần với k bằng 3, chạy khoảng 0,03 giây |

## 6. Lựa chọn và lý do

`reference_line` chọn giải pháp 2. Với k bằng 3, số phép so sánh tăng theo `3n - 6`, trong khi giải pháp 1 tăng theo `n(n - 1)/2`. Kết quả đo cũng cho thấy giải pháp 2 nhanh hơn rõ và đạt giới hạn 2 giây cho 100 lần gọi trên 5.000 giá.

Nếu k gần bằng n, giải pháp 2 cũng mất O(n²), nên lợi thế khi k nhỏ giảm đi. Nếu cần nhiều giá trị k cho cùng một danh mục, có thể xếp một bản sao một lần rồi đọc các vị trí cần dùng. Làm lại việc chọn từ đầu cho từng k sẽ lặp nhiều công việc.

## 7. Chạy tay (k = 3)

Giải pháp 1 có danh sách ban đầu `[259, 99, 149, 389, 129, 99, 459, 75, 199]`. Mỗi lượt cố định thêm một giá lớn ở cuối.

| Lượt Bubble | List làm việc sau lượt | So sánh trong lượt | Tổng so sánh |
|---:|---|---:|---:|
| 1 | `[99, 149, 259, 129, 99, 389, 75, 199, 459]` | 8 | 8 |
| 2 | `[99, 149, 129, 99, 259, 75, 199, 389, 459]` | 7 | 15 |
| 3 | `[99, 129, 99, 149, 75, 199, 259, 389, 459]` | 6 | 21 |
| 4 | `[99, 99, 129, 75, 149, 199, 259, 389, 459]` | 5 | 26 |
| 5 | `[99, 99, 75, 129, 149, 199, 259, 389, 459]` | 4 | 30 |
| 6 | `[99, 75, 99, 129, 149, 199, 259, 389, 459]` | 3 | 33 |
| 7 | `[75, 99, 99, 129, 149, 199, 259, 389, 459]` | 2 | 35 |
| 8 | `[75, 99, 99, 129, 149, 199, 259, 389, 459]` | 1 | 36 |

Kết quả là phần tử chỉ số 2, bằng `99`, sau 36 phép so sánh.

Giải pháp 2 bắt đầu từ cùng danh sách nhưng chỉ cần ba lượt chọn.

| Lượt chọn | List làm việc sau lượt | So sánh trong lượt | Tổng so sánh |
|---:|---|---:|---:|
| 1 | `[75, 99, 149, 389, 129, 99, 459, 259, 199]` | 8 | 8 |
| 2 | `[75, 99, 149, 389, 129, 99, 459, 259, 199]` | 7 | 15 |
| 3 | `[75, 99, 99, 389, 129, 149, 459, 259, 199]` | 6 | 21 |

Kết quả cũng là `99`, sau 21 phép so sánh. Danh sách gốc của cả hai giải pháp vẫn là `[259, 99, 149, 389, 129, 99, 459, 75, 199]`.

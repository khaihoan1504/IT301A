# Phân tích và thiết kế ghép chuyến đi chung

## 1. Input / Output

| Hàm | Đầu vào | Trả về trong trường hợp thường | Trả về trong các bẫy |
|---|---|---|---|
| `route_of` | `pickup: str`, `dropoff: str` | Tuple `(điểm đón, điểm đến)` đã bỏ khoảng trắng hai đầu và chuyển sang chữ hoa | Giữ nguyên chiều đi và chuẩn hóa các cách viết như `"mỹ đình "` và `"Mỹ Đình"` về `"MỸ ĐÌNH"` |
| `match_v1` | `list[tuple[str, str, str]]` theo thứ tự đặt, mỗi mục gồm mã khách, điểm đón, điểm đến | `(pairs, waiting)` với `pairs` là `list[tuple[str, str]]` theo thứ tự ghép, khách chờ đứng trước. `waiting` là `list[str]` theo thứ tự khách bắt đầu chờ | Tuyến ngược chiều chờ riêng. Tuyến cùng chiều sau chuẩn hóa ghép được. Bỏ qua yêu cầu lặp của khách đang chờ trên cùng tuyến. Dữ liệu rỗng trả `([], [])`. Với 50.000 tuyến có đủ hai khách, trả 50.000 cặp và danh sách chờ rỗng, nhưng phải quét hàng chờ nhiều lần |
| `match_v2` | Cùng kiểu đầu vào với `match_v1` | Cùng kiểu và nội dung kết quả với `match_v1` | Xử lý giống `match_v1` với tuyến ngược chiều, cách viết khác nhau, tự ghép và dữ liệu rỗng. Tra bảng băm giúp xử lý 100.000 yêu cầu trong giới hạn 1 giây ở bài kiểm tra |
| `match_lines` | Cùng kiểu đầu vào với `match_v1` | `list[str]` chứa các dòng `Ghép <khách chờ> + <khách mới>`, rồi một dòng `Còn chờ: <các mã khách>` | Dùng kết quả của `match_v2`. Với đầu vào rỗng hoặc đã ghép hết người chờ, dòng cuối là `Còn chờ: không có` |

## 2. Giải pháp 1 dùng danh sách chờ

Danh sách chờ lưu từng cặp `(tuyến, mã khách)`. Khi có yêu cầu mới, tìm từ đầu danh sách. Nếu ghép được thì xóa người vừa được ghép. Nếu tuyến chưa có ai chờ thì thêm khách mới vào cuối.

Trong ví dụ, `KH01` vào danh sách với tuyến Mỹ Đình → Nội Bài. Yêu cầu của `KH03` chuẩn hóa về cùng tuyến, nên phép duyệt tìm được `KH01` và xóa mục đó sau khi ghép. Tuyến Nội Bài → Mỹ Đình của `KH04` có thứ tự điểm khác và được thêm vào danh sách chờ.

```text
cặp ← danh sách rỗng
chờ ← danh sách rỗng
với mỗi (khách, điểm đón, điểm đến) theo thứ tự đặt
    tuyến ← route_of(điểm đón, điểm đến)
    duyệt chờ đến khi tìm được mục có tuyến trùng
    nếu chưa thấy mục cùng tuyến
        thêm (tuyến, khách) vào cuối chờ
    nếu có mục cùng tuyến và khác mã khách
        thêm (khách chờ, khách) vào cặp và xóa mục khỏi chờ
trả về (cặp, danh sách mã khách trong chờ)
```

## 3. Giải pháp 2 dùng bảng băm

Dùng tuyến đã chuẩn hóa làm khóa của `dict` và mã khách làm giá trị. Với mỗi yêu cầu mới, tra khóa để tìm khách chờ trong O(1) trung bình. Sau khi ghép, xóa khóa đó. Lần sau có khách chờ trên tuyến này, khóa được thêm vào cuối theo thứ tự chèn của `dict`.

`KH01` được lưu dưới khóa `("MỸ ĐÌNH", "NỘI BÀI")`. `KH03` tra đúng khóa đó, ghép với `KH01` và xóa mục này. `KH04` tra khóa `("NỘI BÀI", "MỸ ĐÌNH")` và được ghi vào bảng dưới khóa riêng.

```text
cặp ← danh sách rỗng
chờ ← bảng băm theo thứ tự chèn
với mỗi (khách, điểm đón, điểm đến) theo thứ tự đặt
    tuyến ← route_of(điểm đón, điểm đến)
    khách chờ ← tra chờ theo tuyến
    nếu chưa có khách chờ
        chờ[tuyến] ← khách
    nếu có khách chờ và khác mã khách
        thêm (khách chờ, khách) vào cặp và xóa khóa tuyến khỏi chờ
trả về (cặp, danh sách giá trị trong chờ theo thứ tự chèn)
```

## 4. Đo thời gian và số phép so sánh

Đo trên CPython 3.15.2 64-bit, Windows 11 Pro, AMD Ryzen 5 7500F. Mỗi lần đo dùng `n` yêu cầu trên `n` tuyến riêng biệt `P0 → D`, `P1 → D`, ..., nên cuối cùng mọi khách đều còn chờ. Dùng `timeit.repeat` với `number=1`, `repeat=3` và lấy giá trị nhỏ nhất. Dữ liệu đầu vào được tạo trước khi tính giờ.

| Số yêu cầu | GP1 (giây) | GP2 (giây) | Số phép so sánh tuyến của GP1 | Số phép so sánh tuyến của GP2 |
|---:|---:|---:|---:|---:|
| 2.000 | 0,048527 | 0,000329 | 1.999.000 | 0 |
| 4.000 | 0,234489 | 0,000684 | 7.998.000 | 0 |
| 8.000 | 0,891406 | 0,001524 | 31.996.000 | 0 |

Mỗi lần gọi `__eq__` trên khóa tuyến tăng biến đếm thêm 1. Phép đo này chạy riêng với `PYTHONHASHSEED=0`. GP1 so sánh `0 + 1 + … + (n - 1) = n(n - 1)/2` lần. GP2 vẫn tính băm, tra và chèn khóa ở mỗi yêu cầu, nhưng mẫu này không có hai khóa với cùng giá trị băm nên không gọi phép so sánh bằng nhau của tuple.

Để đo lại từ thư mục `ss15/ex2`, chạy đoạn sau trong Python với `PYTHONHASHSEED=0` được đặt trước khi khởi động.

```python
from timeit import repeat
import ghep_chuyen as match

original_route_of = match.route_of


class CountedRoute(tuple):
    comparisons = 0
    __hash__ = tuple.__hash__

    def __eq__(self, other):
        CountedRoute.comparisons += 1
        return super().__eq__(other)


def count_comparisons(algorithm, requests):
    CountedRoute.comparisons = 0
    match.route_of = lambda pickup, dropoff: CountedRoute(original_route_of(pickup, dropoff))
    try:
        algorithm(requests)
        return CountedRoute.comparisons
    finally:
        match.route_of = original_route_of


for n in (2_000, 4_000, 8_000):
    requests = [(f"KH{i}", f"P{i}", "D") for i in range(n)]
    for algorithm in (match.match_v1, match.match_v2):
        elapsed = min(repeat(lambda: algorithm(requests), number=1, repeat=3))
        print(n, algorithm.__name__, f"{elapsed:.6f}", count_comparisons(algorithm, requests))
```

## 5. So sánh và lựa chọn

Các độ phức tạp dưới đây tính theo `n` yêu cầu, với độ dài mã khách và tên điểm được xem là hằng số. Nếu độ dài thay đổi, cần tính thêm chi phí chuẩn hóa, băm, so sánh và định dạng các chuỗi được xử lý.

| Tiêu chí | Giải pháp 1 | Giải pháp 2 |
|---|---|---|
| Thời gian (Big-O) | O(n²) xấu nhất do quét danh sách và có thể dịch các phần tử sau khi xóa | O(n) trung bình do tra, thêm và xóa theo khóa. Va chạm hàng loạt có thể đưa thời gian xấu nhất lên O(n²) |
| Bộ nhớ phụ (Big-O) | O(n) xấu nhất vì mọi yêu cầu có thể tạo mục chờ | O(n) xấu nhất vì mỗi tuyến có thể cần một khóa đang chờ |
| Kết quả đo ở 8.000 yêu cầu | 0,891406 giây, 31.996.000 phép so sánh tuyến | 0,001524 giây và 0 phép so sánh bằng nhau giữa các khóa tuyến trong mẫu đo |
| Dễ đọc, dễ bảo trì | Dễ theo dõi từng mục trong danh sách. Cần giữ đúng thứ tự khi xóa và dừng duyệt | Mỗi tuyến ánh xạ thẳng tới một khách. Thứ tự kết quả dựa vào thứ tự chèn của `dict` |
| Phù hợp với bối cảnh | Dùng được với bộ dữ liệu nhỏ để đối chiếu kết quả | Phù hợp giờ cao điểm. Bài kiểm tra ghép và định dạng 100.000 yêu cầu chạy khoảng 0,07 giây trên máy đo |

`match_lines` chọn `match_v2`. Ở mẫu 8.000 yêu cầu, cách này mất khoảng 0,002 giây, còn bản duyệt danh sách mất gần 0,9 giây. `dict` cũng giữ được thứ tự khách còn chờ. Sau khi ghép, hàm duyệt kết quả một lượt để tạo các dòng. Nếu xem độ dài chuỗi là cố định, hàm chạy trung bình O(n) và dùng O(n) bộ nhớ.

## 6. Chạy tay tám yêu cầu

Ký hiệu tuyến trong bảng gồm A = Mỹ Đình → Nội Bài, B = Hoàn Kiếm → Nội Bài, C = Nội Bài → Mỹ Đình và D = Cầu Giấy → Hà Đông. Cột so sánh đếm số lần kiểm tra hai khóa tuyến bằng nhau ở riêng từng bước. Với GP2, một lượt ghép so sánh khóa ở cả thao tác `get` và `del`. Yêu cầu lặp của `KH06` chỉ cần so sánh khóa khi `get`.

| Bước | Yêu cầu | GP1 (danh sách chờ) | GP2 (bảng chờ, theo thứ tự chèn) | Cặp đã ghép | So sánh GP1 | So sánh GP2 |
|---:|---|---|---|---|---:|---:|
| 1 | `KH01`, A | `[(A, KH01)]` | `{A: KH01}` | `[]` | 0 | 0 |
| 2 | `KH02`, B | `[(A, KH01), (B, KH02)]` | `{A: KH01, B: KH02}` | `[]` | 1 | 0 |
| 3 | `KH03`, `mỹ đình ` → `nội bài` (A) | `[(B, KH02)]` | `{B: KH02}` | `[(KH01, KH03)]` | 1 | 2 |
| 4 | `KH04`, C | `[(B, KH02), (C, KH04)]` | `{B: KH02, C: KH04}` | `[(KH01, KH03)]` | 1 | 0 |
| 5 | `KH05`, B | `[(C, KH04)]` | `{C: KH04}` | `[(KH01, KH03), (KH02, KH05)]` | 1 | 2 |
| 6 | `KH06`, A | `[(C, KH04), (A, KH06)]` | `{C: KH04, A: KH06}` | `[(KH01, KH03), (KH02, KH05)]` | 1 | 0 |
| 7 | `KH06`, A (lặp) | `[(C, KH04), (A, KH06)]` | `{C: KH04, A: KH06}` | `[(KH01, KH03), (KH02, KH05)]` | 2 | 1 |
| 8 | `KH07`, D | `[(C, KH04), (A, KH06), (D, KH07)]` | `{C: KH04, A: KH06, D: KH07}` | `[(KH01, KH03), (KH02, KH05)]` | 2 | 0 |
| | Tổng số phép so sánh | | | | **9** | **5** |

Hai giải pháp cho cùng thứ tự cặp đã ghép và danh sách còn chờ `KH04`, `KH06`, `KH07`.

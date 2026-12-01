# Phản biện mã do AI viết: báo cáo khách hàng thân thiết

## 1. Các bộ dữ liệu thử

| Bộ | Dữ liệu (buyers, min_orders) | Kết quả đúng | Kết quả của mã AI | Đúng / Sai | Sau khi sửa (hàm 1 / hàm 2) |
|---|---|---|---|---|---|
| 1 | `(["KH01", "KH02", "KH01"], 2)` | `["KH01"]` | `[]` | Sai | `["KH01"]` / `["KH01"]` |
| 2 | `(["kh03 ", "KH03", "KH02"], 2)` | `["KH03"]` | `[]` | Sai | `["KH03"]` / `["KH03"]` |
| 3 | `(["KH09", "KH09", "KH02", "KH02"], 2)` | `["KH02", "KH09"]` | `["KH09", "KH02"]` | Sai | `["KH02", "KH09"]` / `["KH02", "KH09"]` |
| 4 | `(["KH01", "kh01", " KH01 "], 3)` | `["KH01"]` | `[]` | Sai | `["KH01"]` / `["KH01"]` |
| 5 | `(["KH01", "KH02", "KH03"], 2)` | `[]` | `[]` | Đúng | `[]` / `[]` |
| 6 | `([], 1)` | `[]` | `[]` | Đúng | `[]` / `[]` |

## 2. Các lỗi tìm được

| Lỗi | Bộ dữ liệu làm lộ lỗi | Dòng lệnh gây lỗi | Nguyên nhân |
|---|---|---|---|
| 1 | Bộ 1: `(["KH01", "KH02", "KH01"], 2)` | `if buyers.count(b) > min_orders and b not in result:` | Dùng phép so sánh lớn hơn nghiêm ngặt (`>`) thay vì lớn hơn hoặc bằng (`>=`), nên khách có **đúng** `min_orders` đơn bị loại khỏi danh sách nhận quà. |
| 2 | Bộ 2: `(["kh03 ", "KH03", "KH02"], 2)` | `if buyers.count(b) > min_orders and b not in result:` và `result.append(b)` | Không chuẩn hóa chuỗi đầu vào (`.strip().upper()`), dẫn đến `"kh03 "` và `"KH03"` bị xem là hai khách khác nhau và không được gộp đơn. |
| 3 | Bộ 3: `(["KH09", "KH09", "KH02", "KH02"], 2)` | `return result` (thiếu bước sắp xếp) | Danh sách `result` chỉ thêm khách theo thứ tự xuất hiện đầu tiên trong `buyers` mà không sắp xếp tăng dần theo mã khách như yêu cầu nghiệp vụ. |

### Chạy tay lỗi 1
- **Bộ dữ liệu nhỏ nhất làm lộ lỗi:** `buyers = ["KH01", "KH01"]`, `min_orders = 2` (kết quả đúng phải là `["KH01"]`).
- **Từng bước thực thi của mã AI:**
  1. Khởi tạo `result = []`.
  2. Lần lặp 1 (`b = "KH01"`): `buyers.count("KH01")` trả về `2`. Kiểm tra điều kiện `2 > 2` $\rightarrow$ `False` $\rightarrow$ bỏ qua, không thêm vào `result`.
  3. Lần lặp 2 (`b = "KH01"`): `buyers.count("KH01")` trả về `2`. Kiểm tra điều kiện `2 > 2` $\rightarrow$ `False` $\rightarrow$ bỏ qua.
  4. Kết thúc vòng lặp: hàm trả về `[]` (sai vì khách `"KH01"` đã đặt đủ 2 đơn).

### Chạy tay lỗi 2
- **Bộ dữ liệu nhỏ nhất làm lộ lỗi:** `buyers = ["kh03 ", "KH03"]`, `min_orders = 2` (kết quả đúng phải là `["KH03"]`).
- **Từng bước thực thi của mã AI:**
  1. Khởi tạo `result = []`.
  2. Lần lặp 1 (`b = "kh03 "`): `buyers.count("kh03 ")` chỉ đếm các chuỗi khớp y hệt nên trả về `1` (không gộp `"KH03"`). Điều kiện `1 >= 2` là `False` $\rightarrow$ bỏ qua.
  3. Lần lặp 2 (`b = "KH03"`): `buyers.count("KH03")` trả về `1`. Điều kiện `1 >= 2` là `False` $\rightarrow$ bỏ qua.
  4. Kết thúc vòng lặp: hàm trả về `[]` (sai vì cùng một khách `KH03` đã đặt 2 đơn).

### Chạy tay lỗi 3
- **Bộ dữ liệu nhỏ nhất làm lộ lỗi:** `buyers = ["KH09", "KH09", "KH02", "KH02"]`, `min_orders = 2` (kết quả đúng phải là `["KH02", "KH09"]`).
- **Từng bước thực thi của mã AI (giả sử đã sửa lỗi `>=`):**
  1. Khởi tạo `result = []`.
  2. Lần lặp 1 (`b = "KH09"`): `count("KH09") = 2 >= 2` và `"KH09" not in result` $\rightarrow$ `result` thành `["KH09"]`.
  3. Lần lặp 2 (`b = "KH09"`): `"KH09" not in result` là `False` $\rightarrow$ bỏ qua.
  4. Lần lặp 3 (`b = "KH02"`): `count("KH02") = 2 >= 2` và `"KH02" not in result` $\rightarrow$ `result` thành `["KH09", "KH02"]`.
  5. Lần lặp 4 (`b = "KH02"`): `"KH02" not in result` là `False` $\rightarrow$ bỏ qua.
  6. Hàm trả về `["KH09", "KH02"]` không theo thứ tự tăng dần.

## 3. Độ phức tạp thật của mã AI

Số lần so sánh của count() với n đơn của n khách khác nhau: Vòng lặp `for` chạy $n$ lượt; mỗi lượt `buyers.count(b)` phải duyệt qua toàn bộ $n$ phần tử của danh sách `buyers` để so sánh từng phần tử $\rightarrow$ tổng cộng $n \times n = n^2$ phép so sánh.

Số lần so sánh của `in result`: Với $n$ khách khác nhau (giả sử `min_orders = 1` nên khách nào cũng đủ điều kiện được thêm vào `result`), ở lượt thứ $i$ ($i = 0, 1, \dots, n-1$), `result` đang có $i$ phần tử và `b not in result` phải quét hết $i$ phần tử đó $\rightarrow$ tổng số phép so sánh là $0 + 1 + 2 + \dots + (n - 1) = \frac{n(n - 1)}{2}$.

Big-O thời gian: $O(n^2)$ ; bộ nhớ phụ: $O(n)$ (do `result` có thể lưu tới $n$ mã khách khi tất cả khách đều đạt ngưỡng).

Thời gian đo với 50.000 đơn: ... giây (Python 3.13, máy Windows 10 - AMD Ryzen 5 7500F / Intel Core i5-6300U) *(bạn chạy `python than_thiet.py` và điền đúng số giây đo được trên máy vào chỗ `...`)*

## 4. Nhật ký giữ – sửa – loại bỏ

| Phần trong mã của AI | Quyết định (giữ / sửa / loại bỏ) | Lý do |
|---|---|---|
| Vòng lặp `for b in buyers` | Sửa | Giữ cấu trúc duyệt qua danh sách đơn nhưng đổi sang duyệt trên danh sách bản sao đã chuẩn hóa `.strip().upper()` để không làm thay đổi dữ liệu gốc. |
| `buyers.count(b) > min_orders` | Sửa | Đổi dấu `>` thành `>=` để tính đúng các khách có số đơn đúng bằng ngưỡng `min_orders`, và đếm trên danh sách đã chuẩn hóa. |
| `b not in result` và `append` | Giữ | Đảm bảo mỗi mã khách đủ điều kiện chỉ xuất hiện một lần duy nhất trong danh sách kết quả `result`. |
| Giá trị trả về `result` | Sửa | Bổ sung `result.sort()` trước khi `return result` để danh sách trả về luôn xếp tăng dần theo mã khách. |
| Lời giải thích "O(n), bộ nhớ phụ O(1)" | Loại bỏ | Sai về mặt thuật toán: `count()` và `in result` bên trong vòng lặp làm độ phức tạp thời gian là $O(n^2)$ và bộ nhớ phụ là $O(n)$. |

## 5. Giải pháp thứ hai

Ý tưởng: Tạo một danh sách mới chứa toàn bộ mã khách đã chuẩn hóa (`.strip().upper()`), sau đó sắp xếp danh sách này tăng dần bằng `sorted()` ($O(n \log n)$). Khi các đơn của cùng một khách đã nằm liền kề nhau, chỉ cần duyệt một lượt duy nhất qua danh sách để đếm số lần xuất hiện liên tiếp của từng mã; nếu đạt từ `min_orders` trở lên thì thêm vào `result` (kết quả tự động đã tăng dần và không trùng lặp, không cần dùng `set`, `dict` hay `collections`).

Mã giả:

```text
HÀM loyal_customers_fast(buyers, min_orders):
    NẾU buyers rỗng HOẶC min_orders <= 0 THÌ:
        TRẢ VỀ []

    sorted_buyers ← SẮP XẾP TĂNG DẦN([chuẩn_hóa(b) VỚI MỌI b TRONG buyers])
    result ← []
    current ← sorted_buyers[0]
    count ← 1

    DUYỆT b TỪ phần tử thứ 2 ĐẾN hết sorted_buyers:
        NẾU b == current THÌ:
            count ← count + 1
        NGƯỢC LẠI:
            NẾU count >= min_orders THÌ:
                THÊM current VÀO result
            current ← b
            count ← 1

    NẾU count >= min_orders THÌ:
        THÊM current VÀO result

    TRẢ VỀ result
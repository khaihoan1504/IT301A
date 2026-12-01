# Phân tích và thiết kế: ước lượng thời gian chạy báo cáo đêm

## 1. Input / Output

| Hàm | Đầu vào (kiểu dữ liệu) | Trả về khi hợp lệ | Trả về trong các bẫy |
|---|---|---|---|
| `normalize(complexity)` | `complexity`: chuỗi ký tự (`str`) biểu diễn độ phức tạp thời gian | Một chuỗi chuẩn thuộc `SUPPORTED` (`"O(1)"`, `"O(log n)"`, `"O(n)"`, `"O(n log n)"`, `"O(n^2)"`) | - **Bẫy 1 (cách viết không thống nhất):** `" o(log N) "` $\rightarrow$ `"O(log n)"`; `"O( n log n )"` $\rightarrow$ `"O(n log n)"`; `"O(n²)"` $\rightarrow$ `"O(n^2)"`.<br>- **Bẫy 2 (không hỗ trợ):** `"O(n^3)"`, `"O(2^n)"` (hoặc kiểu khác `str`) $\rightarrow$ `None`. |
| `estimate_steps(complexity, n)` | `complexity`: chuỗi độ phức tạp (`str`)<br>`n`: số lượng dữ liệu (`int`, `n > 0`) | Số nguyên (`int`) ước lượng số bước theo bảng độ phức tạp, tối thiểu là `1` | - **Bẫy 1:** Nhận diện đúng các dạng chuẩn hóa như `" o(log N) "`, `"O(n²)"`.<br>- **Bẫy 2:** Độ phức tạp không hỗ trợ $\rightarrow$ `None`.<br>- **Bẫy 3 (`n = 1`):** `"O(log n)"` và `"O(n log n)"` vẫn trả về `1` (không trả về `0`).<br>- **Bẫy 4 (`n <= 0`):** Trả về `None`.<br>- **Bẫy 5 (số rất lớn):** Dùng số nguyên Python (`int`) chính xác cho các giá trị lớn như `4 * 10**12` với `O(n^2)` khi `n = 2.000.000`. |
| `growth_ratio(complexity, n1, n2)` | `complexity`: chuỗi độ phức tạp (`str`)<br>`n1`, `n2`: cỡ dữ liệu trước và sau (`int`, `> 0`) | Số thực (`float`) bằng số bước với `n2` chia cho số bước với `n1`, làm tròn 1 chữ số thập phân (`round(..., 1)`) | - **Bẫy 2 & 4:** Nếu `estimate_steps` với `n1` hoặc `n2` trả về `None` (do độ phức tạp không hỗ trợ hoặc `n <= 0`) $\rightarrow$ trả về `None`.<br>- **Bẫy 3:** Khi `n1 = 1` hoặc `n2 = 1`, mẫu số/tử số dùng số bước tối thiểu `1`, tránh chia cho `0`. |
| `fits_window(complexity, n, steps_per_second, seconds)` | `complexity`: chuỗi độ phức tạp (`str`)<br>`n`: cỡ dữ liệu (`int`)<br>`steps_per_second`: tốc độ xử lý (`int` hoặc số bước/giây)<br>`seconds`: độ dài khung giờ (`int` giây) | Chuỗi thông báo (`str`):<br>- `"Kịp: cần khoảng <steps> bước, khung giờ cho phép <allowed> bước."`<br>- `"Không kịp: cần khoảng <steps> bước, vượt <diff> bước."` | - **Bẫy 2:** Độ phức tạp không hỗ trợ (ví dụ `" O(2^n) "`) $\rightarrow$ `"Không hỗ trợ độ phức tạp O(2^n)."` (giữ nguyên cách viết sau khi bỏ khoảng trắng hai đầu).<br>- **Bẫy 4:** `n <= 0` $\rightarrow$ `"Số lượng dữ liệu phải lớn hơn 0."`<br>- **Bẫy 5:** Tính toán số bước lớn bằng số nguyên chính xác, không dùng số thực/làm tròn sai lệch. |

## 2. Các bước chuẩn hóa

Thứ tự các bước biến đổi một chuỗi đầu vào bất kỳ:
- **Bước 1:** Kiểm tra `isinstance(complexity, str)` (nếu không phải chuỗi thì trả về `None`). Xóa toàn bộ khoảng trắng (`" "` $\rightarrow$ `""`) và đổi ký tự `"²"` thành `"^2"`.
- **Bước 2:** Chuyển toàn bộ chuỗi sang chữ thường (`.lower()`) rồi viết hoa chữ `"o"` đầu tiên nếu bắt đầu bằng `"o"` (`"O" + cleaned[1:]`).
- **Bước 3:** Đối chiếu chuỗi sau chuẩn hóa với từng phần tử `item` trong `SUPPORTED` (đã bỏ khoảng trắng khi so sánh) để trả về đúng chuỗi chuẩn `item` (hoặc `None` nếu không khớp).

| Cách viết | Sau bước 1 (xóa `" "`, đổi `"²"` $\rightarrow$ `"^2"`) | Sau bước 2 (`.lower()`, viết hoa `"O"` đầu) | ... (so khớp `SUPPORTED`) | Kết quả |
|---|---|---|---|---|
| `" o(log N) "` | `"o(logN)"` | `"O(logn)"` | Khớp dạng không dấu cách của `"O(log n)"` | `"O(log n)"` |
| `"O( n log n )"` | `"O(nlogn)"` | `"O(nlogn)"` | Khớp dạng không dấu cách của `"O(n log n)"` | `"O(n log n)"` |
| `"O(n²)"` | `"O(n^2)"` | `"O(n^2)"` | Khớp `"O(n^2)"` trong `SUPPORTED` | `"O(n^2)"` |

## 3. Mã giả của estimate_steps; vì sao dùng halvings

```text
HÀM estimate_steps(complexity, n):
    NẾU n KHÔNG PHẢI KIỂU int HOẶC n LÀ bool HOẶC n <= 0 THÌ:
        TRẢ VỀ None

    norm ← normalize(complexity)
    NẾU norm LÀ None THÌ:
        TRẢ VỀ None

    NẾU norm == "O(1)" THÌ:
        steps ← 1
    NGƯỢC LẠI NẾU norm == "O(log n)" THÌ:
        steps ← halvings(n)
    NGƯỢC LẠI NẾU norm == "O(n)" THÌ:
        steps ← n
    NGƯỢC LẠI NẾU norm == "O(n log n)" THÌ:
        steps ← n * halvings(n)
    NGƯỢC LẠI NẾU norm == "O(n^2)" THÌ:
        steps ← n * n
    NGƯỢC LẠI:
        TRẢ VỀ None

    TRẢ VỀ GIÁ TRỊ LỚN NHẤT TRONG (1, steps)
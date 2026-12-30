# Phân tích và thiết kế: báo cáo doanh thu theo tuần và so với kỳ trước

## 1. Input / Output

| Hàm | Đầu vào (kiểu dữ liệu) | Trả về khi hợp lệ | Trả về trong các bẫy |
|---|---|---|---|
| `build_prefix` | `revenue: list[int]` | List tổng cộng dồn dài n + 1, bắt đầu bằng 0 | Sổ rỗng trả `[0]`, giữ nguyên nguồn |
| `period_total` | Prefix và hai ngày kiểu `int` | Số nguyên tổng doanh thu gồm cả hai ngày | Ngày 0, âm, vượt n hoặc đầu lớn hơn cuối báo `ValueError("khoảng ngày không hợp lệ")` |
| `week_totals` | `prefix: list[int]` từ build_prefix | List tổng mỗi tuần kể từ ngày 1 | Tuần cuối lấy tới hết sổ, sổ rỗng trả `[]` |
| `growth` | Prefix, ngày đầu và cuối | Tuple `(kỳ này, kỳ trước, chênh lệch)` | Khoảng hiện tại sai vẫn báo ValueError. Kỳ trước thiếu dữ liệu trả `(kỳ này, None, None)` |
| `period_line` | Prefix, ngày đầu và cuối | Chuỗi tổng, kỳ trước và chênh có dấu, kể cả `+0` | Thiếu kỳ trước ghi `chưa đủ dữ liệu kỳ trước`. Khoảng sai được ghi vào dòng tương ứng |
| `report` | `revenue: list[int]`, `periods: list[tuple[int, int]]` | List gồm dòng tổng tuần và các dòng kỳ | Dựng prefix một lần. Sổ rỗng có dòng `Chưa có doanh thu`. Một kỳ sai không chặn các kỳ khác |

## 2. Đổi ngày trên lịch sang phép trừ trên prefix

| Cần tính | Đoạn revenue[lo:hi] | Phép trừ | Điều kiện |
|---|---|---|---|
| kỳ f đến l | `revenue[f-1:l]` | `prefix[l] - prefix[f-1]` | `1 <= f <= l <= n` |
| tuần thứ w, đặt f = 7(w-1)+1, l = min(7w,n) | `revenue[7(w-1):min(7w,n)]` | `prefix[l] - prefix[f-1]` | w bắt đầu từ 1, f không vượt n |
| kỳ liền trước, độ dài d = l-f+1 | `revenue[f-d-1:f-1]` | `prefix[f-1] - prefix[f-d-1]` | Kỳ hiện tại hợp lệ và `f-d >= 1` |

Ngày trên lịch bắt đầu từ 1, chỉ số list bắt đầu từ 0. Prefix ở vị trí t chứa tổng t ngày đầu, nên trừ tổng trước ngày f khỏi tổng đến hết ngày l. Kỳ trước có ngày đầu f-d và ngày cuối f-1. Khi kỳ hiện tại hợp lệ, chỉ cần kiểm tra f-d ít nhất bằng 1 để kỳ trước nằm trọn trong sổ. Các đoạn revenue trong bảng dùng để giải thích đổi chỉ số, code lấy tổng bằng phép trừ prefix.

## 3. Mảng cộng dồn của 16 ngày và ba kỳ chạy tay

```text
Ngày     0   1   2   3   4   5   6   7   8   9  10  11  12  13  14  15  16
Prefix   0  42  80 131 191 266 346 393 432 487 550 620 708 799 851 895 953
```

- Ngày 8 đến 14 có 7 ngày. Tổng hiện tại là `851 - 393 = 458`. Kỳ trước ngày 1 đến 7 có tổng `393 - 0 = 393`. Chênh `+65`.
- Ngày 15 đến 16 có 2 ngày. Tổng hiện tại `953 - 851 = 102`. Kỳ trước ngày 13 đến 14 có tổng `851 - 708 = 143`. Chênh `-41`.
- Ngày 3 đến 5 có 3 ngày. Tổng hiện tại `266 - 80 = 186`. Kỳ trước phải là ngày 0 đến 2 nên trả `(186, None, None)`.

## 4. Bộ dữ liệu thử

| Đầu vào | Kết quả mong đợi | Kết quả chạy thật |
|---|---|---|
| `growth(prefix, 2, 2)` | `(38, 42, -4)` | `(38, 42, -4)` |
| Ngày 8 đến 14 | `(458, 393, 65)` | `(458, 393, 65)` |
| Ngày 15 đến 16 | `(102, 143, -41)` | `(102, 143, -41)` |
| Ngày 3 đến 5 | `(186, None, None)` | `(186, None, None)` |
| Ngày 9 đến 16 | `(521, 432, 89)`, kỳ trước vừa chạm ngày 1 | `(521, 432, 89)` |
| Các khoảng `(5,3)`, `(0,4)`, `(10,17)` | Hàm tổng báo ValueError, dòng báo cáo ghi khoảng sai | Đúng thông báo với từng khoảng, các kỳ hợp lệ vẫn được in |
| Tổng tuần trên sổ 16 ngày | `[393, 458, 102]` | `[393, 458, 102]` |
| Sổ rỗng, yêu cầu ngày 1 đến 1 | Dòng chưa có doanh thu rồi dòng khoảng ngày sai | Đúng hai dòng như dự đoán |
| 100.000 ngày, 100.000 kỳ theo bộ test | 100.001 dòng, hoàn tất dưới 2 giây | Đạt, mục test chạy khoảng 0,19 giây gồm chuẩn bị dữ liệu |

## 5. Độ phức tạp

`build_prefix` mất O(n) thời gian và O(n) bộ nhớ. `period_total`, `growth` và `period_line` xử lý một kỳ trong O(1) khi xem độ dài dòng kết quả là cố định. `week_totals` có O(n/7) thời gian và bộ nhớ cho kết quả. Cả tuần và kỳ trước đều gọi lại `period_total` để dùng cùng quy tắc kiểm tra và phép trừ.

Với q kỳ, `report` dựng prefix một lần, duyệt các tuần và q khoảng nên có thời gian O(n + q), bộ nhớ O(n + q) gồm prefix và các dòng trả về. Nếu cộng lại từng ngày cho mỗi kỳ, tổng thời gian xấu nhất là O(nq). Với n và q đều bằng 100.000, cách đó có thể cần khoảng 10 tỷ lượt cộng, trong khi prefix chỉ cần O(n) để chuẩn bị và vài phép toán mỗi kỳ.

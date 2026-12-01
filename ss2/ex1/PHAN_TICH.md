# Phân tích lỗi: tra cứu đơn hàng theo mã

## 1. Các giá trị của i với danh sách 4 đơn; đơn không bao giờ được xét

- Với danh sách 4 đơn (`len(orders) = 4`), điều kiện `i < len(orders) - 1` tương đương `i < 3`, nên `i` chỉ chạy qua các giá trị: **`0`, `1`, `2`**.
- Đơn ở vị trí cuối cùng (`i = 3`, mã `DH1004`) **không bao giờ được xét**.

## 2. Bảng chạy tay lần tra DH0903

| Lượt | i | checked | Đơn đang xét | Ghi chú |
|---|---|---|---|---|
| 1 | 1 | 1 | `DH0901` (Đã giao) | Không khớp mã `DH0903`, tăng `checked` lên 1 và `i` lên 1 |
| 2 | 1 | 1 | `DH0902` (Đã hủy) | Gặp `"Đã hủy"` nên chạy `continue`, bỏ qua `checked += 1` và `i += 1` |
| 3 | 1 | 1 | `DH0902` (Đã hủy) | Tiếp tục gặp `"Đã hủy"` và chạy `continue`, `i` và `checked` giữ nguyên |

Từ **lượt 2** trở đi, giá trị của `i` không còn thay đổi (luôn bằng `1`).

Vì sao vòng lặp không dừng: Khi `i = 1`, đơn `orders[1]` (`DH0902`) có trạng thái `"Đã hủy"` làm kích hoạt lệnh `continue`, nhảy thẳng về đầu vòng `while` mà bỏ qua câu lệnh `i += 1` ở cuối thân vòng lặp. Do `i` mãi giữ nguyên giá trị `1` nên điều kiện `1 < 2` luôn đúng, tạo thành vòng lặp vô hạn.

## 3. Dòng lệnh bỏ qua i += 1 và cách viết lại thân vòng lặp

- **Dòng lệnh gây bỏ qua `i += 1`:** Lệnh `continue` bên trong nhánh `if orders[i]["status"] == "Đã hủy":` (dòng 8).
- **Cách viết lại thân vòng lặp để `i` luôn tăng ở mọi lượt:**

```python
while i < len(orders):
    checked += 1
    if orders[i]["status"] != "Đã hủy" and orders[i]["code"] == code:
        return i, checked
    i += 1
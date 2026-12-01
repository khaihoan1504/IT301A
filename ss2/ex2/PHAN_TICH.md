# Phân tích lỗi: chia lô đơn hàng cho kho

## 1. Kiểu dữ liệu của batch / 2; biểu thức chia đôi làm tròn lên

- Phép `batch / 2` trong Python luôn trả về kiểu **số thực (`float`)**, kể cả khi chia hết (ví dụ `1000 / 2` ra `500.0`).
- Biểu thức chia đôi làm tròn lên chỉ dùng số nguyên: `(batch + 1) // 2`.
- Kiểm tra với `625` đơn: `(625 + 1) // 2 = 626 // 2 = 313` (lô lớn hơn có `313` đơn, lô còn lại có `312` đơn; tổng `313 + 312 = 625`, không mất đơn nào).

## 2. Chạy tay 1.000 đơn, sức chứa 500

| Lượt | batch trước | Điều kiện batch >= capacity | batch sau |
|---|---|---|---|
| 1 | 1000 | `1000 >= 500` (Đúng) | 500.0 |
| 2 | 500.0 | `500.0 >= 500` (Đúng) | 250.0 |
| 3 | 250.0 | `250.0 >= 500` (Sai) | Dừng vòng lặp |

- **Vì sao bị chia thêm một lần:** Sau lượt 1, `batch` đã đạt đúng sức chứa (`500`), nhưng vì dùng dấu `>=` nên điều kiện `500 >= 500` vẫn đúng, khiến vòng lặp chạy thừa thêm 1 lượt nữa thành `250`.
- **Cách sửa điều kiện:** Đổi `while batch >= capacity:` thành `while batch > capacity:`.

## 3. Vì sao capacity = 0 làm vòng lặp không dừng

(Ví dụ với `n_orders = 100`, `capacity = 0`, dùng biểu thức chia nguyên làm tròn lên `(batch + 1) // 2`)

| Lượt | batch |
|---|---|
| 1 | 100 → 50 |
| 2 | 50 → 25 |
| 3 | 25 → 13 |
| 4 | 13 → 7 |
| ... | ... → 2 → 1 → 1 → 1 (lặp mãi ở 1) |

- **Vì sao vòng lặp không bao giờ dừng:**
  - Nếu dùng phép chia thực `/`: `batch` giảm dần về `0` nhưng luôn $\ge 0$ (ngay cả khi về `0.0` thì điều kiện `0.0 >= 0` vẫn đúng).
  - Nếu dùng phép chia nguyên làm tròn lên `(batch + 1) // 2`: khi `batch` giảm xuống `1`, `(1 + 1) // 2` vẫn bằng `1`. Vì `1 > 0` luôn đúng nên vòng lặp kẹt mãi ở giá trị `1`.
- **Kiểm tra cần thêm trước vòng lặp:**
  ```python
  if capacity <= 0:
      return None
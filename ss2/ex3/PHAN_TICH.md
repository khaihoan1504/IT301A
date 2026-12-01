# Phân tích và thiết kế: khung giờ cao điểm

## 1. Input / Output

| Hàm | Đầu vào (kiểu dữ liệu) | Trả về khi hợp lệ | Trả về trong các bẫy |
|---|---|---|---|
| `parse_hour(text)` | `text`: chuỗi ký tự (`str`), biểu diễn thời điểm dạng `"HH:MM"` | Số nguyên (`int`) từ `0` đến `23` (ví dụ `"20:15"` $\rightarrow$ `20`) | - **Bẫy 1 (thừa khoảng trắng):** `" 09:05 "` $\rightarrow$ vẫn trả về `9`.<br>- **Bẫy 2 (sai định dạng / ngoài khoảng):** `"24:10"`, `"07:60"`, `"9:05"`, `"ab:cd"`, `""` $\rightarrow$ trả về `None` (không văng lỗi). |
| `count_by_hour(times)` | `times`: danh sách (`list[str]`) chứa các chuỗi thời điểm đặt hàng | Bộ `(counts, invalid_count)`:<br>- `counts`: `list` gồm đúng 24 số nguyên (`int`), ô thứ `h` là số đơn ở giờ `h`.<br>- `invalid_count`: `int`, số dòng bị lỗi. | - **Bẫy 1 & 2:** Các dòng lỗi được cộng vào `invalid_count`, không làm dừng hàm.<br>- **Bẫy 5 (rỗng / toàn lỗi):** `counts` gồm 24 số `0`, `invalid_count` bằng số phần tử lỗi (hoặc `0` nếu `times` rỗng). |
| `peak_hour_message(times)` | `times`: danh sách (`list[str]`) chứa các chuỗi thời điểm đặt hàng | Chuỗi (`str`): `"Giờ cao điểm: HH:00 - HH:59 (X đơn). Bỏ qua Y dòng lỗi."` | - **Bẫy 3 (hai giờ bằng nhau):** Chọn khung giờ sớm hơn (ví dụ giờ `08` và `13` cùng 2 đơn $\rightarrow$ chọn `08:00 - 08:59`).<br>- **Bẫy 4 (giờ 1 chữ số):** Hiển thị đủ 2 chữ số có số `0` ở đầu (`00:00 - 00:59`, `08:00 - 08:59`).<br>- **Bẫy 5 (không có đơn hợp lệ):** `"Chưa có đơn hàng hợp lệ. Bỏ qua Y dòng lỗi."` |

## 2. Vì sao 24 ô đếm là đủ; các ô khác 0 sau kịch bản chạy thử

- **Vì sao 24 ô đếm là đủ:** Một ngày chỉ có đúng 24 khung giờ tròn cố định (đánh số từ `0` đến `23`). Bài toán chỉ cần biết *tổng số lượng đơn* của mỗi khung giờ chứ không cần thông tin chi tiết của từng đơn hàng riêng lẻ, nên chỉ cần một mảng 24 phần tử `counts[0..23]` để cộng dồn trực tiếp số đơn theo chỉ số giờ.
- **Các ô khác 0 sau kịch bản chạy thử** với danh sách `["20:15", " 09:05 ", "20:47", "13:30", "24:10", "21:02", "07:60", "20:59", "9:05", "13:01", "21:40"]` (3 dòng lỗi `"24:10"`, `"07:60"`, `"9:05"` bị bỏ qua):

| Giờ | Số đơn |
|---|---|
| 9 | 1 |
| 13 | 2 |
| 20 | 3 |
| 21 | 2 |

## 3. Các bước kiểm tra trong parse_hour

Các bước kiểm tra một chuỗi đầu vào `text` theo thứ tự:
1. **Kiểm tra kiểu dữ liệu:** Nếu `text` không phải kiểu `str` thì trả về `None`.
2. **Loại bỏ khoảng trắng thừa:** Gọi `cleaned = text.strip()` để xử lý trường hợp dư khoảng trắng hai đầu (Bẫy 1).
3. **Kiểm tra độ dài và dấu phân cách:** Nếu `len(cleaned) != 5` hoặc `cleaned[2] != ":"` thì trả về `None` (loại bỏ chuỗi rỗng, thiếu số 0 như `"9:05"`, hoặc sai ký tự phân cách như `"12-30"`).
4. **Kiểm tra ký tự chữ số:** Tách 2 ký tự giờ `cleaned[:2]` và 2 ký tự phút `cleaned[3:]`; nếu một trong hai không phải toàn chữ số (`.isdigit()`) thì trả về `None`.
5. **Ép kiểu và kiểm tra miền giá trị:** Chuyển giờ và phút sang `int`. Nếu `0 <= hour <= 23` và `0 <= minute <= 59` thì trả về `hour`; ngược lại (ví dụ giờ `24`, phút `60`) trả về `None`.

- **Vì sao phải kiểm tra độ dài và dấu `:` trước khi gọi `int()`:**
  - Nếu gọi `int()` trực tiếp trên chuỗi sai định dạng (như `"ab:cd"`, `""`, hay `"12-30"`), Python sẽ ném ra ngoại lệ `ValueError` và làm chương trình dừng đột ngột (vi phạm yêu cầu xử lý an toàn ở Bẫy 2).
  - Việc kiểm tra độ dài bằng 5, ký tự thứ ba là `":"` và hai phần còn lại đều là chữ số tốn chi phí $O(1)$ nhưng đảm bảo `int()` luôn thực thi an toàn mà không cần dùng khối `try/except`.

## 4. Mã giả của peak_hour_message

```text
HÀM peak_hour_message(times):
    counts, invalid_count ← count_by_hour(times)

    peak_hour ← 0
    max_orders ← 0

    DUYỆT hour TỪ 0 ĐẾN 23:
        NẾU counts[hour] > max_orders THÌ:    // Dùng dấu '>' (không dùng '>=')
            max_orders ← counts[hour]
            peak_hour ← hour

    NẾU max_orders == 0 THÌ:
        TRẢ VỀ "Chưa có đơn hàng hợp lệ. Bỏ qua " + invalid_count + " dòng lỗi."

    hh ← định dạng peak_hour đủ 2 chữ số (thêm '0' ở đầu nếu < 10)
    TRẢ VỀ "Giờ cao điểm: " + hh + ":00 - " + hh + ":59 (" + max_orders + " đơn). Bỏ qua " + invalid_count + " dòng lỗi."
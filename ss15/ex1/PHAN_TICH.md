# Phân tích và thiết kế sổ tài xế

## 1. Input / Output

| Hàm hoặc phương thức | Đầu vào | Trả về trong trường hợp thường | Trả về trong các bẫy |
|---|---|---|---|
| `normalize` | `code: str` | Chuỗi đã bỏ khoảng trắng hai đầu và chuyển thành chữ hoa | `" tx1002 "` và `"Tx1002"` đều thành `"TX1002"` |
| `is_valid_code` | `code: str` đã chuẩn hóa | `True` nếu mã bắt đầu bằng `TX` và có đúng 4 hoặc 5 chữ số từ `0` đến `9` | `False` nếu mã rỗng, sai tiền tố, sai độ dài hoặc chứa ký tự ngoài dạng mã |
| `DriverRegistry()` | Không có | Một sổ rỗng với bộ đếm bằng `0` | Sổ rỗng trả về `0` khi đếm tài xế sẵn sàng |
| `register` | `code: str`, `name: str` | `Đã đăng ký TX1001: An` và lưu với trạng thái `Nghỉ` | Mã sai trả `Mã không hợp lệ: <mã>`. Mã trùng trả `Mã đã tồn tại: <mã>` và giữ thông tin đã lưu. Cả hai thông báo dùng mã đã chuẩn hóa |
| `set_status` | `code: str`, `status: str` | `<mã>: <trạng thái>`. Tăng hoặc giảm bộ đếm khi tài xế chuyển vào hoặc ra khỏi `Sẵn sàng` | Trả `Trạng thái không hợp lệ: <trạng thái>` trước khi tra tài xế. Với trạng thái hợp lệ, mã vắng hoặc sai dạng trả `Không có tài xế <mã>`. Đặt lại cùng trạng thái vẫn trả thông báo thành công và giữ nguyên bộ đếm |
| `lookup` | `code: str` | `TX1002 \| Trần Thị Bình \| Đang chở khách` | Mã viết khác kiểu vẫn tìm đúng tài xế. Mã vắng hoặc sai dạng trả `Không có tài xế <mã>` |
| `count_available` | Không có | `int` là số tài xế `Sẵn sàng` | Trả `0` khi sổ rỗng. Với 100.000 tài xế và một nửa sẵn sàng, mỗi lần gọi trả `50000` |

## 2. Chạy tay sáu lệnh `set_status`

Sau khi đăng ký hai tài xế, cả hai ở trạng thái `Nghỉ` và bộ đếm bằng `0`.

| Lệnh | Trạng thái TX1001 | Trạng thái TX1002 | Bộ đếm |
|---|---|---|---:|
| `set_status("TX1001", "Sẵn sàng")` | Sẵn sàng | Nghỉ | 1 |
| `set_status("tx1002", "Sẵn sàng")` | Sẵn sàng | Sẵn sàng | 2 |
| `set_status("TX1002", "Đang chở khách")` | Sẵn sàng | Đang chở khách | 1 |
| `set_status("TX1001", "Sẵn sàng")` | Sẵn sàng | Đang chở khách | 1 |
| `set_status("TX9999", "Nghỉ")` | Sẵn sàng | Đang chở khách | 1 |
| `set_status("TX1001", "Bay")` | Sẵn sàng | Đang chở khách | 1 |

## 3. Giá trị lưu trong `HashTable`

Khóa là mã đã chuẩn hóa. Giá trị là danh sách hai phần tử `[tên, trạng_thái]`. `get` trả về tham chiếu đến danh sách đó, nên `set_status` gán vào `driver[1]` để sửa trực tiếp trạng thái trong ô.

Sau khi đăng ký hai tài xế, bảng vẫn có 8 ô. Hàm băm đưa `TX1001` và `TX1002` lần lượt vào ô 4 và ô 5. Mỗi ô chứa một danh sách các cặp khóa và giá trị, nên các khóa trùng chỉ số có thể cùng nằm trong một ô.

```text
Ô 4 ──► [["TX1001", ["Nguyễn Văn An", "Nghỉ"]]]
Ô 5 ──► [["TX1002", ["Trần Thị Bình", "Nghỉ"]]]
```

## 4. Bộ đếm sẵn sàng

`_available_count` bắt đầu từ `0`. `set_status` cộng `1` khi chuyển vào `Sẵn sàng` và trừ `1` khi rời trạng thái này. Đăng ký mới, đặt lại cùng trạng thái và các lệnh bị từ chối đều giữ nguyên bộ đếm. `count_available()` chỉ đọc thuộc tính, nên chi phí mỗi lần gọi là O(1).

Nếu duyệt sổ gồm 100.000 tài xế, mỗi lần gọi cần 100.000 phép so sánh trạng thái. Gọi 100.000 lần sẽ cần 10.000.000.000 phép so sánh, chưa tính chi phí duyệt các ô của bảng băm.

## 5. Kiểm tra mã đã tồn tại

`register` chuẩn hóa rồi xác thực mã trước khi gọi `HashTable.get`. Bảng băm tính chỉ số ô từ mã và chỉ duyệt các cặp trong ô đó. Với mã dài tối đa 7 ký tự và hệ số tải được giữ ở mức tối đa 0,75 sau khi thêm, số phần tử phải kiểm tra trung bình là O(1). Chuẩn hóa trước giúp `" tx1002 "`, `"Tx1002"` và `"TX1002"` cho cùng một khóa, nên có thể phát hiện trùng bất kể cách nhập.

## 6. Bộ dữ liệu thử

Các dòng đầu dùng cùng một sổ theo thứ tự trong bảng. Dòng cuối chạy trên một sổ mới.

| Đầu vào | Kết quả mong đợi | Kết quả chạy thật |
|---|---|---|
| `register(" tx1002 ", "Bình")`, rồi `lookup("Tx1002")` | `Đã đăng ký TX1002: Bình` và `TX1002 \| Bình \| Nghỉ` | `Đã đăng ký TX1002: Bình` và `TX1002 \| Bình \| Nghỉ` |
| `register("tx1002", "Tên mới")`, rồi `lookup("TX1002")` | `Mã đã tồn tại: TX1002` và `TX1002 \| Bình \| Nghỉ` | `Mã đã tồn tại: TX1002` và `TX1002 \| Bình \| Nghỉ` |
| `register("", "X")` | `"Mã không hợp lệ: "` | `"Mã không hợp lệ: "` |
| `register("TX12a4", "X")` | `Mã không hợp lệ: TX12A4` | `Mã không hợp lệ: TX12A4` |
| Lần lượt đăng ký mã `TX`, `TX123`, `TX123456`, `AB1234` | Mỗi lần trả `Mã không hợp lệ: <mã>` | Cả bốn lần trả `Mã không hợp lệ: <mã>` với mã tương ứng |
| Đặt `Sẵn sàng` cho `TX1002` hai lần và đếm sau mỗi lần | `TX1002: Sẵn sàng` cả hai lần, bộ đếm lần lượt là `1`, `1` | `TX1002: Sẵn sàng` cả hai lần, bộ đếm lần lượt là `1`, `1` |
| Đặt `Đang chở khách` cho `TX1002`, rồi đếm | `TX1002: Đang chở khách` và `0` | `TX1002: Đang chở khách` và `0` |
| Gọi `set_status("TX9999", "Bay")`, rồi `set_status("TX9999", "Nghỉ")` và đếm | `Trạng thái không hợp lệ: Bay`, `Không có tài xế TX9999` và `0` | `Trạng thái không hợp lệ: Bay`, `Không có tài xế TX9999` và `0` |
| Đăng ký 100.000 mã từ `TX00000` đến `TX99999`, đánh dấu mã lẻ sẵn sàng, gọi hàm đếm 100.000 lần | `50000` tài xế sẵn sàng, tổng các lần đếm là `5000000000`, thời gian dưới `3` giây | `50000` tài xế sẵn sàng, tổng `5000000000`, đo bằng `timeit` khoảng `0,285` giây |

## 7. Độ phức tạp

Gọi `n` là số tài xế, `m` là độ dài mã trước khi chuẩn hóa và `L` là độ dài dòng trả về. Sau khi xác thực, mã dùng để băm dài tối đa 7 ký tự. Bảng và dữ liệu lưu lâu dài chiếm O(n) bộ nhớ theo số tài xế, chưa tính nội dung các chuỗi tên.

| Hàm hoặc phương thức | Thời gian | Bộ nhớ phụ và lý do |
|---|---|---|
| `normalize` | O(m) để xử lý chuỗi | O(m) cho chuỗi chuẩn hóa |
| `is_valid_code` | O(1) vì kiểm tra độ dài trước khi đọc hậu tố | O(1) vì hậu tố có tối đa 5 ký tự |
| `DriverRegistry.__init__` | O(1) vì tạo 8 ô và khởi tạo bộ đếm | O(1) cho bảng băm ban đầu |
| `register` | O(m + L) trung bình khấu hao. Xấu nhất O(n + m + L) khi dồn khóa vào cùng ô hoặc mở rộng bảng | O(m + L) cho mã và thông báo. Khi mở rộng, cần thêm O(n) ô trong lúc chuyển dữ liệu |
| `set_status` | O(m + L) trung bình. Xấu nhất O(n + m + L) nếu ô có nhiều khóa va chạm | O(m + L) cho mã và thông báo. Cập nhật bản ghi và bộ đếm tại chỗ |
| `lookup` | O(m + L) trung bình. Xấu nhất O(n + m + L) nếu ô có nhiều khóa va chạm | O(m + L) cho mã và dòng kết quả |
| `count_available` | O(1) vì đọc một thuộc tính | O(1) |

Với mã hợp lệ, `HashTable._index` băm trong O(1) thời gian và bộ nhớ phụ. `get` và `put` duyệt một ô, mất O(1) trung bình, O(n) khi mọi khóa dồn vào ô đó. `put` được khấu hao trung bình O(1) vì `_resize` gấp đôi sức chứa và phân phối lại các cặp trong O(n) thời gian và O(n) bộ nhớ phụ. `size` và `load_factor` đọc các bộ đếm trong O(1) thời gian và bộ nhớ phụ.

# Phân tích và thiết kế tra cứu hàng loạt mã vận đơn

## 1. Input / Output

| Hàm | Đầu vào (kiểu dữ liệu) | Trả về khi hợp lệ | Trả về trong các bẫy |
|---|---|---|---|
| `is_strictly_sorted` | `codes: list[str]` | `bool`, trả `True` khi mọi mã nhỏ hơn mã ngay sau | List rỗng và một mã trả `True`. Có một cặp đảo thứ tự hoặc bằng nhau trả `False` |
| `find_code` | List mã tăng ngặt và `code: str` đã chuẩn hóa | Tuple `(vị trí: int, bước: int)`. Mỗi lần xét phần tử giữa tăng một bước, kể cả lần tìm thấy | Mã vắng trả `(None, bước)`. List rỗng trả `(None, 0)`. Mã đầu và cuối vẫn tính đủ lượt xét |
| `lookup_report` | `codes: list[str]`, `queries: list[str]` | List dòng kết quả và một dòng tổng lượt, tổng bước nhị phân, tổng bước tuần tự | Kiểm tra list mã trước khi tra. List sai chỉ trả dòng báo lỗi. Mã cần tra được chuẩn hóa. Mã rỗng in `(trống): bỏ qua`, giữ nguyên các bộ đếm. Mã nguồn rỗng cho kết quả không có với 0 bước. Danh sách tra rỗng chỉ có dòng tổng 0 |

## 2. Giải thuật find_code và lưu đồ

B1. Đặt `left = 0`, `right = len(codes) - 1`, `steps = 0`.

B2. Khi `left <= right`, tính `middle = (left + right) // 2`, lấy `codes[middle]` một lần vào biến `current` và tăng `steps` thêm 1.

B3. Nếu `current == code`, trả vị trí giữa và số bước. Nếu `current < code`, đặt `left = middle + 1`. Trường hợp còn lại đặt `right = middle - 1`.

B4. Nếu đoạn tìm đã rỗng, trả `(None, steps)`.

Trong suốt quá trình, nếu mã có mặt thì vị trí của nó vẫn nằm trong đoạn từ left đến right, gồm cả hai đầu. Mỗi lần thất bại loại bỏ phần tử giữa và một nửa đoạn còn lại. Số bước đếm số phần tử giữa đã xét, dù mỗi phần tử có thể được dùng trong hai phép so sánh giá trị.

```mermaid
flowchart TD
    A([Bắt đầu]) --> B[Khởi tạo left, right, steps]
    B --> C{left nhỏ hơn hoặc bằng right?}
    C -- Không --> D([Trả None và steps])
    C -- Có --> E[Tính middle, lấy current, tăng steps]
    E --> F{current bằng code?}
    F -- Có --> G([Trả middle và steps])
    F -- Không --> H{current nhỏ hơn code?}
    H -- Có --> I[left bằng middle cộng 1]
    H -- Không --> J[right bằng middle trừ 1]
    I --> C
    J --> C
```

## 3. Chạy tay tra GH10230

List mã mẫu có tám phần tử, từ vị trí 0 đến 7. Mã GH10230 nằm ở cuối.

| Bước | left | right | middle | Mã xét | Xử lý |
|---:|---:|---:|---:|---|---|
| 1 | 0 | 7 | 3 | GH10088 | Nhỏ hơn mã cần tìm, đặt left = 4 |
| 2 | 4 | 7 | 5 | GH10160 | Nhỏ hơn mã cần tìm, đặt left = 6 |
| 3 | 6 | 7 | 6 | GH10194 | Nhỏ hơn mã cần tìm, đặt left = 7 |
| 4 | 7 | 7 | 7 | GH10230 | Tìm thấy, trả `(7, 4)` |

## 4. Kiểm tra thứ tự một lần hay từng lượt

`lookup_report` gọi `is_strictly_sorted` một lần trước vòng duyệt các mã cần tra. Nếu không tăng ngặt, hàm trả ngay `["Danh sách mã chưa xếp tăng dần hoặc có mã trùng"]`.

Với n mã và q lượt tra, kiểm tra một lần mất O(n), sau đó tìm hết các lượt mất O(q log n), tổng O(n + q log n) khi n ít nhất bằng 2. Kiểm tra lại trong từng lượt làm phát sinh O(qn) thời gian, gần với chi phí tìm tuần tự.

Với 100.000 mã và 10.000 lượt, kiểm tra một lần cần tối đa 99.999 phép so sánh cặp kề nhau. Nếu kiểm tra lại 10.000 lần thì riêng bước này cần đến 999.990.000 phép so sánh. `find_code` nhận điều kiện list tăng ngặt từ nơi gọi và chỉ thực hiện phần tìm nhị phân.

## 5. Bộ dữ liệu thử

Ký hiệu C là list tám mã trong kịch bản của đề. Mỗi dòng được tính kết quả mong đợi trước khi chạy, sau đó đối chiếu với hàm hoặc bộ test tương ứng.

| Đầu vào | Kết quả mong đợi | Kết quả chạy thật |
|---|---|---|
| `lookup_report(C, [" gh10021 "])` | `GH10021: vị trí 0, 3 bước` và tổng 1 lượt, 3 bước nhị phân, 1 bước tuần tự | Đúng hai dòng như dự đoán |
| List mã `GH10047, GH10021`, tra GH10021 | Chỉ dòng `Danh sách mã chưa xếp tăng dần hoặc có mã trùng` | Đúng một dòng báo lỗi |
| List mã `GH10021, GH10021`, tra GH10021 | Chỉ dòng báo lỗi như trên | Đúng một dòng báo lỗi |
| `lookup_report([], ["GH10021"])` | `GH10021: không có, 0 bước` và tổng 1 lượt, 0 bước cho cả hai cách | Đúng hai dòng như dự đoán |
| `lookup_report(C, [])` | Chỉ `Tổng: 0 lượt, 0 bước nhị phân, 0 bước tuần tự` | Đúng dòng tổng |
| `find_code(C, "GH10021")` và `find_code(C, "GH10230")` | `(0, 3)` và `(7, 4)` | `(0, 3)` và `(7, 4)` |
| `find_code(C, "GH00000")` và `find_code(C, "GH99999")` | `(None, 3)` và `(None, 4)` | `(None, 3)` và `(None, 4)` |
| Kịch bản gồm GH10088, mã viết thường GH10021, GH10230, GH10100 và chuỗi trắng | Bốn lượt hợp lệ, tổng 11 bước nhị phân, 21 bước tuần tự. Chuỗi trắng bị bỏ qua | Đúng tất cả các dòng của kịch bản |
| 100.000 mã, 10.000 lượt theo bộ test | 10.001 dòng, mỗi lượt tối đa 17 bước, hoàn tất dưới 2 giây | Đạt toàn bộ kiểm tra. Mục test gồm tạo dữ liệu chạy khoảng 0,14 giây |

## 6. Độ phức tạp

Với độ dài mã được xem là cố định, `is_strictly_sorted` mất O(n) thời gian và O(1) bộ nhớ phụ. `find_code` mất O(log n) thời gian với n ít nhất bằng 2 và O(1) bộ nhớ phụ. List rỗng hoặc một mã được xử lý trong O(1).

`lookup_report` có thời gian O(n + q log n) với n ít nhất bằng 2. Với n bằng 0 hoặc 1, thời gian O(n + q). Mỗi dòng rỗng vẫn được xử lý để ghi báo cáo nhưng không làm tăng số lượt hay số bước. Bộ nhớ dùng cho list kết quả là O(q), các bộ đếm và chỉ số tìm dùng O(1).

Số bước tuần tự được suy ra từ kết quả tìm. Tìm thấy ở vị trí i thì cần i + 1 bước, không thấy thì cần n bước. Hàm cộng các số này trực tiếp vào báo cáo.

Khi n = 100.000, một lượt tìm nhị phân cần tối đa `floor(log2(n)) + 1 = 17` bước. 10.000 lượt có tối đa 170.000 bước, cộng lần kiểm tra thứ tự ban đầu khoảng 100.000 phép so sánh. Tìm tuần tự có thể cần 1.000.000.000 bước nếu tất cả lượt đều vắng. Nếu các lượt đều tìm thấy và phân bố đều theo vị trí, tổng bước tuần tự kỳ vọng khoảng 500.005.000.

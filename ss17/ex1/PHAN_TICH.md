# Phân tích và thiết kế thứ tự lấy hàng

## 1. Input / Output

| Hàm | Đầu vào (kiểu dữ liệu) | Trả về khi hợp lệ | Trả về trong các bẫy |
|---|---|---|---|
| `priority_rank` | `label: str` | Số nguyên `0`, `1`, `2` ứng với Hỏa tốc, Nhanh, Tiêu chuẩn | Bỏ khoảng trắng hai đầu và chuyển về cùng kiểu chữ trước khi so sánh. `" hỏa tốc "` trả `0`, `"NHANH"` trả `1`. Nhãn lạ hoặc rỗng trả `-1` |
| `time_to_minutes` | `text: str` | Số phút từ 0 giờ, ví dụ `"08:05"` trả `485` | Giờ phải có đúng dạng `HH:MM`, dùng chữ số từ `0` đến `9`. `24:00`, `8:05`, `07:60`, `ab:cd` và chuỗi rỗng đều trả `-1` |
| `dispatch_order` | `orders: list[tuple[str, str, str]]` gồm mã, nhãn ưu tiên và giờ | `list[str]` chứa các dòng hợp lệ đã xếp theo ưu tiên, giờ, mã. Nhãn được in theo `LABELS` | Nhãn sai được báo trước giờ sai. Các dòng `Bỏ qua ...` nằm sau đơn hợp lệ, theo thứ tự nhận. Cùng mức và giờ thì so mã theo chuỗi. Đầu vào rỗng trả `["Không có đơn"]`. Dữ liệu gốc giữ nguyên và bộ 5.003 đơn gần đúng thứ tự phải xong dưới 1 giây |

## 2. Dữ liệu dùng để so sánh hai đơn

Đổi mỗi đơn hợp lệ thành tuple `(hạng, số_phút, mã)`. Python so sánh tuple từ trái sang phải, nên một phép so sánh giữa hai tuple đáp ứng đủ ba quy tắc. Ví dụ `LZ1003` Hỏa tốc lúc `08:40` thành `(0, 520, "LZ1003")`, còn `LZ1004` Nhanh lúc `07:55` thành `(1, 475, "LZ1004")`. Đơn Hỏa tốc đứng trước dù đặt muộn hơn.

```text
với mỗi (mã, nhãn, giờ)
    hạng ← priority_rank(nhãn)
    nếu hạng sai thì ghi dòng bỏ qua và xét đơn tiếp theo
    số_phút ← time_to_minutes(giờ)
    nếu giờ sai thì ghi dòng bỏ qua và xét đơn tiếp theo
    thêm (hạng, số_phút, mã) vào danh sách hợp lệ
```

## 3. Chọn thuật toán

Xét 5.000 đơn lớn đã xếp đúng thứ tự, sau đó thêm ba đơn Hỏa tốc có mã tăng dần như bộ test. Chỉ đếm các lần so sánh khóa của hai đơn.

| Thuật toán | Số phép so sánh ước lượng (Bẫy 5) | Nhận xét |
|---|---|---|
| Selection | `5003 × 5002 / 2 = 12.512.503` | Mỗi lượt vẫn tìm đơn nhỏ nhất trong toàn bộ đoạn còn lại |
| Bubble có cờ, quét từ trái sang phải | Khoảng 12,5 triệu. Với vòng quét thu ngắn sau mỗi lượt là 12.512.502 | Mỗi đơn nhỏ ở cuối chỉ đi sang trái một vị trí mỗi lượt. Cần 5.000 lượt có đổi chỗ và một lượt để xác nhận đã xong |
| Insertion | `4.999 + 5.000 + 5.001 + 5.001 = 20.001` | 4.999 lần kiểm tra phần đã đúng. Ba đơn mới lần lượt đi qua 5.000 đơn thường, với hai lần so sánh thêm với đơn Hỏa tốc đã chèn |

Chọn Insertion sort vì phần lớn danh sách đã đúng thứ tự. Thuật toán giữ phần đầu đã xếp, lấy từng đơn mới rồi dịch các đơn đứng sai vị trí sang phải để chèn vào.

Cờ dừng sớm của Bubble chỉ dừng khi một lượt quét hoàn toàn không có đổi chỗ. Với chiều quét trái sang phải, các đơn Hỏa tốc ở cuối cần nhiều lượt để đi lên đầu, nên cờ này ít giúp ích. Nếu viết Bubble theo chiều phải sang trái thì dữ liệu này thuận lợi hơn, vì mỗi lượt có thể đưa một đơn nhỏ lên đầu. Bảng trên xét phiên bản trái sang phải.

## 4. Giải thuật từng bước và lưu đồ

B1. Nếu danh sách rỗng, trả `["Không có đơn"]`.

B2. Duyệt dữ liệu để tách các tuple hợp lệ và các thông báo bỏ qua. Kiểm tra mức ưu tiên trước giờ.

B3. Dùng Insertion sort trên danh sách tuple mới. Tại mỗi vị trí, lưu đơn hiện tại, dịch các tuple lớn hơn sang phải rồi chèn đơn vào khoảng trống.

B4. Đổi các tuple thành dòng `mã | nhãn chuẩn | HH:MM`.

B5. Nối các dòng bỏ qua vào cuối và trả kết quả.

```mermaid
flowchart TD
    A([Bắt đầu]) --> B{Danh sách rỗng?}
    B -- Có --> C[Trả về Không có đơn]
    B -- Không --> D{Còn đơn chưa đọc?}
    D -- Có --> E[Đọc một đơn]
    E --> F{Ưu tiên hợp lệ?}
    F -- Không --> G[Ghi lỗi ưu tiên]
    F -- Có --> H{Giờ hợp lệ?}
    H -- Không --> I[Ghi lỗi giờ]
    H -- Có --> J[Thêm tuple vào danh sách hợp lệ]
    G --> D
    I --> D
    J --> D
    D -- Không --> K[Xếp danh sách bằng Insertion sort]
    K --> L[Tạo dòng kết quả và nối các dòng lỗi]
    L --> M([Trả kết quả])
    C --> M
```

## 5. Chạy tay kịch bản

Hai đơn bị bỏ qua là `LZ1005` do nhãn `Siêu tốc` và `LZ1007` do giờ `25:10`. Bảng ghi mã của các đơn hợp lệ sau mỗi lượt chèn. Khóa so sánh vẫn gồm đầy đủ hạng, phút và mã.

| Lượt | Đơn được chèn | Danh sách hợp lệ sau lượt |
|---:|---|---|
| Ban đầu | | `LZ1001, LZ1002, LZ1003, LZ1004, LZ1006, LZ0999` |
| 1 | LZ1002 | `LZ1002, LZ1001, LZ1003, LZ1004, LZ1006, LZ0999` |
| 2 | LZ1003 | `LZ1003, LZ1002, LZ1001, LZ1004, LZ1006, LZ0999` |
| 3 | LZ1004 | `LZ1003, LZ1004, LZ1002, LZ1001, LZ1006, LZ0999` |
| 4 | LZ1006 | `LZ1003, LZ1006, LZ1004, LZ1002, LZ1001, LZ0999` |
| 5 | LZ0999 | `LZ0999, LZ1003, LZ1006, LZ1004, LZ1002, LZ1001` |

## 6. Bộ dữ liệu thử

Trong các ô chỉ ghi mã, mã được liệt kê theo thứ tự của các dòng hợp lệ. Các dòng còn có nhãn chuẩn và giờ như dữ liệu tương ứng.

| Đầu vào | Kết quả mong đợi | Kết quả chạy thật |
|---|---|---|
| `[("LZ1", " hỏa tốc ", "08:40"), ("LZ2", "NHANH", "08:00")]` | `LZ1 \| Hỏa tốc \| 08:40`, rồi `LZ2 \| Nhanh \| 08:00` | `LZ1 \| Hỏa tốc \| 08:40`, rồi `LZ2 \| Nhanh \| 08:00` |
| `[("LZ5", "Siêu tốc", "25:10"), ("LZ6", "Nhanh", "25:10"), ("LZ7", "Nhanh", "08:00")]` | Đơn `LZ7` đứng đầu, rồi `Bỏ qua LZ5: mức ưu tiên 'Siêu tốc' không hợp lệ`, rồi `Bỏ qua LZ6: giờ '25:10' không hợp lệ` | Đúng đơn `LZ7`, lỗi ưu tiên `LZ5`, lỗi giờ `LZ6`, theo thứ tự đã tính |
| Ba đơn Hỏa tốc lúc `08:40`, mã lần lượt `LZ1006`, `LZ0999`, `LZ1003` | `LZ0999, LZ1003, LZ1006` | `LZ0999, LZ1003, LZ1006` |
| `[("LZ1", "", "24:00")]` | `["Bỏ qua LZ1: mức ưu tiên '' không hợp lệ"]` | `["Bỏ qua LZ1: mức ưu tiên '' không hợp lệ"]` |
| `time_to_minutes` nhận lần lượt `24:00`, `8:05`, `07:60`, `ab:cd` | Cả bốn lần trả `-1` | `[-1, -1, -1, -1]` |
| Danh sách rỗng | `["Không có đơn"]` | `["Không có đơn"]` |
| Lưu bản sao đầu vào rồi gọi `dispatch_order` trên danh sách có cả đơn đúng và sai | Danh sách gốc bằng bản sao | So sánh trả `True` |
| 5.000 đơn Tiêu chuẩn đã xếp và ba đơn Hỏa tốc cuối danh sách như bộ test | 5.003 dòng. Ba dòng đầu có mã `LZ90000`, `LZ90001`, `LZ90002`. Xong dưới 1 giây | Đủ 5.003 dòng, ba mã đầu đúng thứ tự. Mục test chạy khoảng 0,01 giây |

## 7. Độ phức tạp

Gọi `n` là tổng số đơn, `m` là số đơn hợp lệ. Khi xem độ dài mã và nhãn là cố định, đọc dữ liệu và tạo kết quả mất O(n). Insertion sort mất O(m) ở trường hợp tốt nhất khi danh sách đã xếp và O(m²) ở trường hợp xấu nhất khi danh sách đảo ngược.

Toàn bộ `dispatch_order` có thời gian tốt nhất O(n), xấu nhất O(n²). Nếu gọi `I` là số cặp đứng sai thứ tự, phần xếp mất O(m + I), nên bộ gần xếp xong có ba đơn mới chạy nhanh.

Bộ nhớ phụ là O(n) cho danh sách tuple, dòng lỗi và kết quả. Phần Insertion sort dùng thêm O(1) để giữ đơn đang chèn và chỉ số. `priority_rank` mất thời gian theo độ dài nhãn do chuẩn hóa chuỗi, còn `time_to_minutes` mất O(1) vì chỉ xử lý chuỗi đúng 5 ký tự.

# Phân tích và thiết kế sổ tồn kho Coolmate

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| 1. Tra tồn | Chuỗi mã SKU, ví dụ `at-basic-m` | `AT-BASIC-M: tồn 120`. Mã có tồn 0 vẫn in được số tồn | Mã chưa có in `Lỗi: Không có mã <SKU>` |
| 2. Nhập kho | Chuỗi `SKU xSỐ`, ví dụ `at-basic-s x30` | Cộng vào số tồn hoặc tạo mã mới. In `Đã nhập 30 AT-BASIC-S. Tồn: 30` | Thiếu `x`, SKU sai dạng, số lượng bằng 0 hoặc vượt 10.000 in `Lỗi: Dòng hàng sai dạng: <dòng>` |
| 3. Xuất kho | Chuỗi `SKU xSỐ` | Trừ số lượng rồi in `Đã xuất <số> <SKU>. Tồn: <tồn còn lại>` | Dòng sai dạng báo lỗi như khi nhập. Mã chưa có in `Lỗi: Không có mã <SKU>`. Tồn thấp hơn số cần xuất in `Lỗi: Không đủ hàng <SKU> (còn <k>)` và giữ nguyên số tồn |
| 4. Chọn giải pháp | Chuỗi `1` hoặc `2` trong menu phụ | `Đang dùng giải pháp <số>, giữ <n> mã.`. Mọi mã và tồn được giữ lại, kể cả mã có tồn 0 | Lựa chọn sai in `Lựa chọn không hợp lệ.` |
| 5. Đo | Chọn `5`. Chạy cùng khối thao tác trên 2.000, 4.000 và 8.000 mã | Bảng `n \| giải pháp 1 (ms) \| giải pháp 2 (ms)` | Đo trên các sổ được tạo riêng cho mỗi lần chạy |
| 6. Thoát | Chọn `6` | `Sổ tồn có <n> mã. Tạm biệt!` | Lựa chọn ngoài menu in `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 6.` |

## 2. Luồng chương trình

1. Tạo kho mẫu với `StockV1`, rồi in menu và đọc lựa chọn.
2. Nếu tra tồn, chuyển mã sang chữ hoa rồi tìm trong sổ đang dùng. Nếu nhập hoặc xuất, dùng `parse` tách mã và số lượng. SKU hợp lệ dài 3 đến 15 ký tự, gồm chữ, số hoặc dấu gạch ngang. Số lượng phải trong đoạn từ 1 đến 10.000.
3. Nếu đổi giải pháp, dùng `pairs()` lấy tất cả các mã và số tồn. Thêm từng cặp vào sổ mới, sau đó gán sổ mới cho kho.
4. Nếu đo, chạy `workload` riêng với mỗi giải pháp rồi in bảng kết quả. Khi thao tác báo `ValueError`, menu in dòng bắt đầu bằng `Lỗi:` rồi cho nhập lại. Chọn `6` thì dừng.

## 3. Số đo trên máy của bạn

Dùng `timeit` trên CPython 3.15.2, Windows 11 Pro, AMD Ryzen 5 7500F. Mỗi ô trong bảng đo một lần chạy `workload`, gồm tạo sổ, nhập `n` mã, xuất `n` lần và tra `n` lần.

| n | Giải pháp 1 (ms) | Giải pháp 2 (ms) |
|---:|---:|---:|
| 2.000 | 77,77 | 5,51 |
| 4.000 | 305,03 | 11,08 |
| 8.000 | 1.224,56 | 22,12 |

## 4. Giải pháp 1 dùng danh sách

Mỗi mã lưu trong một cặp `[sku, tồn]`. Tìm từ đầu danh sách, gặp đúng mã thì dừng. Khi nhập một mã mới, thêm cặp vào cuối.

```text
[
  [AT-BASIC-M, 120], [AT-BASIC-L, 80], [QJ-SHORT-M, 45],
  [TAT-COTTON, 300], [AK-GIO-XL, 12], [QL-JOG-L, 0]
]
```

```text
Nhập, xuất hoặc tra (mã, số lượng nếu có)
    chuyển mã sang chữ hoa
    tìm cặp có mã trùng trong cả danh sách
    nếu không tìm thấy
        nếu nhập thì thêm cặp mới và trả số lượng
        nếu tra hoặc xuất thì báo không có mã
    nếu tra thì trả số tồn
    nếu nhập thì cộng số lượng và trả tồn mới
    nếu xuất vượt số tồn thì báo không đủ hàng
    nếu xuất được thì trừ số lượng và trả tồn mới
```

Với `n` mã, tra, nhập hay xuất một mã có sẵn ở vị trí thứ `j` cần kiểm tra `j` cặp. Mã vắng mặt cần kiểm tra đủ `n` cặp. Ví dụ, tìm `AK-GIO-XL` trong kho mẫu cần 5 phép so sánh, tìm `AT-BASIC-S` cần 6. `size()` dùng độ dài danh sách, còn `pairs()` duyệt qua toàn bộ `n` cặp để tạo kết quả.

## 5. Giải pháp 2 dùng bảng băm

Mỗi ô chứa một danh sách các cặp `[sku, tồn]`. Tính giá trị băm bằng cách lần lượt nhân giá trị hiện có với 31 rồi cộng mã Unicode của ký tự. Lấy phần dư khi chia cho số ô để chọn ô cần tìm.

Kho mẫu có 6 mã, bảng có 8 ô và hệ số tải là `6/8 = 0,75`.

```text
Ô 0 → [[QJ-SHORT-M, 45]]
Ô 1 → [[TAT-COTTON, 300]]
Ô 2 → []
Ô 3 → [[AT-BASIC-L, 80]]
Ô 4 → [[AT-BASIC-M, 120]]
Ô 5 → []
Ô 6 → []
Ô 7 → [[AK-GIO-XL, 12], [QL-JOG-L, 0]]
```

```text
Nhập, xuất hoặc tra (mã, số lượng nếu có)
    chuyển mã sang chữ hoa rồi tính ô theo mã
    tìm cặp có mã trùng trong ô đó
    xử lý tra, nhập và xuất giống giải pháp dùng danh sách
    nếu vừa thêm mã mới
        tăng số mã thêm 1
        nếu số mã / số ô > 0,75
            tạo bảng có số ô gấp đôi
            tính lại ô cho từng cặp theo số ô mới
```

Nhập, xuất và tra đều chỉ dò ô đã tính. Nếu mã ở vị trí thứ `j` trong ô, so sánh `j` cặp. Nếu mã chưa có, so sánh hết các cặp của ô đó. Ví dụ, tra `AK-GIO-XL` cần 1 phép so sánh, tra `QL-JOG-L` cần 2. Khi mở rộng, mỗi cặp được chuyển trực tiếp vào ô mới. `size()` đọc số mã đã lưu và `pairs()` duyệt các ô để lấy đủ `n` cặp.

## 6. So sánh 5 tiêu chí và lựa chọn

| Tiêu chí | Giải pháp 1 | Giải pháp 2 |
|---|---|---|
| Thời gian nhập, xuất, tra | O(n) xấu nhất mỗi lần | Tra và xuất O(1) trung bình. Nhập O(1) trung bình khi tính cả các lượt mở rộng. Một lượt có thể lên O(n) khi mở rộng hoặc nhiều khóa cùng ô |
| Bộ nhớ | O(n) để giữ các cặp | O(n) để giữ các ô và cặp. Khi tăng số ô, hai bảng ô cùng tồn tại trong lúc chuyển dữ liệu |
| Kết quả đo | Ở 8.000 mã mất 1.224,56 ms. Khi `n` gấp đôi, thời gian gần gấp bốn | Ở 8.000 mã mất 22,12 ms. Khi `n` gấp đôi, thời gian gần gấp hai trong phép đo |
| Dễ đọc, dễ bảo trì | Dễ xem, dễ kiểm tra bằng tay | Cần theo dõi thêm cách băm và thời điểm mở rộng |
| Phù hợp với kho Coolmate | Hợp với kho nhỏ hoặc để đối chiếu kết quả | Hợp với nhiều mã và tra cứu thường xuyên. Bài thử 100.000 mã chạy khoảng 0,58 giây, trong giới hạn 3 giây |

Khi dùng cho kho nhiều mã, chọn giải pháp 2 vì chỉ cần tra một ô và thời gian đo thấp hơn rõ khi kho tăng kích thước. Nếu đề cho dùng `dict`, em chọn `dict` để ánh xạ từ mã SKU đến số tồn. Tra và cập nhật vẫn có chi phí O(1) trung bình, còn Python quản lý sẵn cách tổ chức và mở rộng bảng.

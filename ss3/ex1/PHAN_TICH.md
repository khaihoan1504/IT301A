# Phân tích và thiết kế: đối soát VNPAY

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| 1. Tóm tắt | Không nhập thêm; hai list giao dịch | Mỗi sổ: số giao dịch, tổng tiền dạng `4.299.000đ` | Sổ rỗng: 0 giao dịch, tổng 0đ |
| 2. Thêm | Sổ 1/2; mã và tiền dạng chuỗi | `Đã thêm VP1005 560.000đ. Sổ có 6 giao dịch.` | Menu phụ sai: `Lựa chọn không hợp lệ.`; lỗi dữ liệu ghi bên dưới |
| 3. Đối soát | Giải pháp 1/2 | Ba nhóm, mã tăng dần; chênh tiền kèm hai số tiền | Nhóm rỗng: `(không có)`; menu phụ sai: `Lựa chọn không hợp lệ.` |
| 4. Đo | Không nhập thêm; n = 1000, 2000, 4000 | Bảng ms/lần và tỉ lệ với n trước | Dữ liệu đo độc lập, không thay sổ đang dùng |
| 5. Thoát | Chuỗi `5` | `Đã lưu biên bản đối soát. Tạm biệt!` | Kết thúc vòng lặp |

`add_tx` bỏ khoảng trắng hai đầu, đổi mã thành chữ hoa. Mã phải bắt đầu bằng VP, sau đó ít nhất 4 chữ số; tiền là số nguyên dương. Kiểm tra mã, trùng mã trong sổ đã chọn, rồi tiền; chỉ append khi tất cả hợp lệ. Cùng mã ở sổ kia vẫn được thêm.

Thông báo lỗi thêm có tiền tố `Lỗi: ` và một trong các nội dung:

- `Mã giao dịch phải gồm VP và 4 chữ số trở lên`
- `Mã <MÃ> đã có trong sổ`
- `Số tiền phải là số nguyên dương`

Menu chính sai (kể cả chữ hoặc rỗng): `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.`

## 2. Luồng chương trình

1. Lấy bản sao hai sổ từ `make_books()`.
2. In menu; đọc lựa chọn dạng chuỗi để nhập chữ không gây lỗi chuyển kiểu.
3. Chọn 1: gọi `summary` cho từng sổ; chọn 2: chọn sổ, đọc đủ mã và tiền, gọi `add_tx`, bắt `ValueError`; chọn 3: chọn thuật toán, gọi hàm rồi định dạng kết quả.
4. Chọn 4: tạo sổ giả lập trước lúc bấm giờ, dùng `timeit`, đổi giây sang ms và chia `number`; từ dòng thứ hai in thời gian hiện tại / thời gian dòng trước.
5. Chọn 5: in lời chào và thoát. Sau các thao tác khác quay lại bước 2. EOF hoặc Ctrl+C kết thúc gọn, không in traceback.

Hàm nghiệp vụ trả dữ liệu hoặc ném `ValueError`; việc nhập và in nằm trong `main.py`.

## 3. Hai giải pháp đối soát

### Giải pháp 1

Dò tuyến tính: với mỗi giao dịch hệ thống, tìm mã đó trong ngân hàng; tìm thấy thì so tiền, không thấy thì ghi thiếu. Duyệt ngân hàng và tìm ngược trong hệ thống để lấy nhóm còn lại. Cuối cùng sắp xếp ba nhóm kết quả.

```text
cho mỗi (mã, tiền) trong hệ thống:
    dò ngân hàng đến khi gặp cùng mã
    không gặp -> chỉ_hệ_thống; gặp nhưng khác tiền -> lệch
cho mỗi mã ngân hàng:
    dò hệ thống; không gặp -> chỉ_ngân_hàng
sắp tăng ba nhóm; trả ba list
```

Minh họa: VP1001 dò qua VP1006 rồi gặp VP1001; VP1003 gặp 98.000đ khác 89.000đ; VP1005 không gặp ở ngân hàng. Lượt ngược phát hiện VP1004 chỉ có ở ngân hàng. Không so theo vị trí của hai sổ.

### Giải pháp 2

Tạo hai bản sao đã sắp theo mã, dùng hai con trỏ i, j. Mã nhỏ hơn không thể xuất hiện ở phần còn lại của sổ kia nên thuộc nhóm chỉ có ở một sổ; mã bằng nhau thì so tiền và tăng cả hai con trỏ. Mỗi bước phải tăng ít nhất một con trỏ để tránh lặp vô hạn.

```text
S = sorted(hệ_thống); B = sorted(ngân_hàng); i = j = 0
khi i, j còn trong hai sổ:
    S[i].mã == B[j].mã: ghi lệch nếu khác tiền; tăng i và j
    S[i].mã < B[j].mã: ghi chỉ_hệ_thống; tăng i
    còn lại: ghi chỉ_ngân_hàng; tăng j
đưa phần dư mỗi sổ vào nhóm tương ứng; trả ba list
```

```text
S: 1001 -> 1002 -> 1003(89k) ->        1005 -> 1006
B: 1001 -> 1002 -> 1003(98k) -> 1004         -> 1006
     khớp    khớp      lệch       chỉ B  chỉ S   khớp
```

Các số trên có tiền tố VP. Kết quả hai cách: `(["VP1005"], ["VP1004"], [("VP1003", 89000, 98000)])`. Một sổ rỗng thì toàn bộ sổ còn lại là nhóm chỉ có; cả hai rỗng trả ba list rỗng. Hai cách không sửa phần tử hoặc thứ tự của sổ gốc.

## 4. So sánh

| Tiêu chí | Giải pháp 1 | Giải pháp 2 |
|---|---|---|
| Tốc độ (Big-O, số đo) | O(nm + r log r); n=m=N thì O(N²), 4000: 1917.231 ms | O(n log n + m log m), 4000: 6.925 ms |
| Bộ nhớ phụ | O(r) kết quả và vùng làm việc khi sắp kết quả | O(n+m), gồm hai bản sao, kết quả và vùng sắp xếp |
| Độ dễ đọc | Dễ hình dung, hai lượt tìm kiếm tương tự | Cần hiểu so mã và hai con trỏ |
| Dễ bảo trì | Dễ sửa nhưng dễ nhầm cờ tìm thấy | Cần xử lý mã bằng nhau và phần dư đầy đủ |
| Phù hợp ngày sale | Không phù hợp 100.000 giao dịch vì bậc hai | Phù hợp, đã qua kiểm tra 100.000 giao dịch trong 2 giây |

Ở đây n, m là số giao dịch hai sổ; r là tổng số mục kết quả, r ≤ n+m. Tính Big-O coi so sánh mã và số tiền là O(1).

Phiên bản Python, máy đo: Python 3.12.10, Windows 10 build 19044, Intel Core i5-6300U @ 2.40 GHz. Đo ngày 02/12/2026; `benchmark((1000, 2000, 4000))`, `number=1`, dữ liệu tạo ngoài thời gian đo.

| n | Giải pháp 1 (ms) | Giải pháp 2 (ms) |
|---|---|---|
| 1.000 | 113.597 | 2.110 |
| 2.000 | 514.690 (x4.53) | 3.986 (x1.89) |
| 4.000 | 1917.231 (x3.73) | 6.925 (x1.74) |

Lựa chọn và lý do: dùng giải pháp 2 cho ngày sale. Chi phí sắp xếp cộng một lượt duyệt thấp hơn hai lượt dò lồng nhau; đổi lại cần bộ nhớ cho bản sao. Mục kiểm tra dữ liệu lớn đạt với 2000 giao dịch thiếu ở ngân hàng và 1010 giao dịch lệch tiền. Các tỉ lệ là số đo thực tế một lần, chịu nhiễu từ máy; xu hướng và phân tích Big-O cần được xem cùng nhau.

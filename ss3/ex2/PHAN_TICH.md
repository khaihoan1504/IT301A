# Phân tích và thiết kế: kiểm tra voucher Lazada

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| 1. Xem lô | Menu phụ 1 toàn bộ hoặc 2 rồi k nguyên dương | Mỗi dòng `<stt>. <mã> \| <giá trị>k`; xem toàn bộ có dòng tổng; xem gần nhất theo thứ tự mới trước | Lô rỗng: `Lô voucher đang trống.`; k sai: `Lỗi: Số voucher phải là số nguyên dương` |
| 2. Phát | Mã, giá trị dạng chuỗi | `Đã phát LZ1X5W6D trị giá 10k. Lô có 8 voucher.` | Mã và giá trị sai: thông báo bên dưới; mã trùng vẫn append |
| 3. Tìm trùng | Menu phụ giải pháp 1/2 | `Mã trùng: LZ3M9P0B (2 lần), LZ8K2Q1A (3 lần)` | Rỗng, một voucher, không trùng: `Không có mã trùng.` |
| 4. Đo | n = 1000, 2000, 4000 | Bảng ms/lần và tỉ lệ tăng | Dữ liệu giả lập riêng, không đổi lô đang dùng |
| 5. Thoát | Chuỗi `5` | `Đã khóa lô voucher. Tạm biệt!` | Thoát vòng lặp |

Mã được strip và viết hoa, phải dài 8 ký tự chữ/số và bắt đầu LZ. Giá trị chỉ là số nguyên 10, 20, 50, 100. Kiểm tra hết rồi mới append để lỗi không thay lô. Lỗi có tiền tố `Lỗi: `:

- `Mã voucher phải có 8 ký tự chữ hoặc số, bắt đầu bằng LZ`
- `Giá trị phải là 10, 20, 50 hoặc 100 (nghìn đồng)`

k lớn hơn số voucher lấy hết, mới nhất trước. Tổng giá trị lô mẫu là 300k. Menu phụ sai: `Lựa chọn không hợp lệ.`; menu chính sai: `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.`

## 2. Luồng chương trình

1. Lấy bản sao lô bằng `make_vouchers()`.
2. Lặp: in menu, đọc chuỗi lựa chọn.
3. Chọn 1: đọc menu phụ, nếu cần đọc và kiểm tra k, chọn toàn bộ hoặc lát cắt cuối đảo ngược; in dữ liệu. Chọn 2: đọc mã và giá trị, gọi `issue`, bắt lỗi và in kết quả.
4. Chọn 3: đọc thuật toán, tìm trùng và in mỗi mã đúng một lần. Chọn 4: dùng `benchmark`, chia tổng thời gian cho `number`, in bảng cùng tỉ lệ với dòng trước.
5. Chọn 5: in lời chào, kết thúc. Chọn sai: thông báo và lặp tiếp. EOF/Ctrl+C kết thúc gọn.

Nghiệp vụ không gọi input/print; menu chịu trách nhiệm giao tiếp. Tạo dữ liệu benchmark trước khi bấm giờ.

## 3. Hai giải pháp tìm mã trùng

### Giải pháp 1

Dò cả lô để đếm từng mã khác nhau. Dùng list `seen_codes` để bỏ qua mã đã đếm. Chỉ thêm kết quả khi số lần ≥ 2 rồi sắp tăng theo mã.

```text
seen = []; result = []
cho mỗi mã trong lô:
    nếu mã thuộc seen: bỏ qua
    thêm mã vào seen
    count = số phần tử cùng mã khi dò toàn bộ lô
    nếu count >= 2: thêm (mã, count) vào result
trả sorted(result)
```

Minh họa: lần đầu gặp LZ8K2Q1A đếm được 3, lần đầu LZ3M9P0B đếm được 2; các lần gặp lại bỏ qua. LZ7T4R2C, LZ1X5W6D có 1 lần nên không ghi kết quả.

### Giải pháp 2

Sắp xếp bản sao list mã, rồi đếm độ dài từng đoạn mã giống nhau. Mỗi đoạn chỉ sinh tối đa một cặp kết quả; không cần list đã gặp.

```text
codes = sorted(các mã trong lô); i = 0
khi i < số mã:
    j = i+1
    tăng j trong khi codes[j] == codes[i]
    nếu j-i >= 2: ghi (codes[i], j-i)
    i = j
```

```text
Lô gốc: 8K2Q1A, 3M9P0B, 8K2Q1A, 7T4R2C, 3M9P0B, 1X5W6D, 8K2Q1A
Sắp mã: 1X5W6D | 3M9P0B 3M9P0B | 7T4R2C | 8K2Q1A 8K2Q1A 8K2Q1A
Số lần:    1            2             1                  3
```

Mỗi mã trên có tiền tố LZ. Trả `[("LZ3M9P0B", 2), ("LZ8K2Q1A", 3)]`. Lô rỗng, một voucher hay mọi mã khác nhau đều trả `[]`; một mã lặp 4 lần trả đúng một cặp có số đếm 4. Hai cách chỉ đọc lô gốc nên giữ nguyên cả giá trị lẫn thứ tự.

## 4. So sánh

| Tiêu chí | Giải pháp 1 | Giải pháp 2 |
|---|---|---|
| Tốc độ (Big-O, số đo) | O(nd + r log r), xấu nhất O(n²); 4000: 1484.763 ms | O(n log n), duyệt nhóm O(n); 4000: 4.754 ms |
| Bộ nhớ phụ | O(d+r) cho mã đã gặp và kết quả | O(n+r), list mã đã sắp và kết quả |
| Độ dễ đọc | Đếm trực tiếp dễ hiểu | Cần hiểu đoạn mã liên tiếp |
| Dễ bảo trì | Phải tránh xuất cùng mã nhiều lần | Cần cập nhật i = j và kiểm tra biên |
| Phù hợp lô 200.000 mã | Không phù hợp khi phần lớn mã khác nhau | Phù hợp, kiểm tra 200.000 voucher trong 2 giây đạt |

n là số voucher, d là số mã khác nhau, r là số mã bị trùng. Chi phí tìm trong `seen_codes` cũng O(d); so sánh mã dài cố định xem là O(1).

Phiên bản Python, máy đo: Python 3.12.10, Windows 10 build 19044, Intel Core i5-6300U @ 2.40 GHz. Đo ngày 02/12/2026 bằng `benchmark((1000, 2000, 4000))`, `number=1`.

| n | Giải pháp 1 (ms) | Giải pháp 2 (ms) |
|---|---|---|
| 1.000 | 78.024 | 0.296 |
| 2.000 | 325.653 (x4.17) | 0.572 (x1.93) |
| 4.000 | 1484.763 (x4.56) | 4.754 (x8.31) |

Lựa chọn và lý do: dùng giải pháp 2 cho lô 200.000 mã, vì tránh đếm lại cả lô cho mỗi mã mới. Bộ kiểm tra xác nhận đúng 2000 mã trùng, mỗi mã 2 lần. Tỉ lệ x8.31 của lần đo nhỏ là dao động thực tế, không phải bằng chứng thuật toán bậc ba; chỉ một lần đo có thể bị ảnh hưởng bởi tải máy. Big-O vẫn O(n log n).

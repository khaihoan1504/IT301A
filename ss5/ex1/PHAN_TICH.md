# Phân tích và thiết kế: xếp pallet Vinamilk

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| 1. Số cách xếp | n nguyên 1–1000, đọc từ chuỗi | `Dãy <n> m có <k> cách xếp (tính bằng <phương pháp>).` | Kết quả quá 30 chữ số: thay k bằng `số có <s> chữ số`; n=1000 có 209 chữ số |
| 2. Số lời gọi | n nguyên 1–30 | `Bản không nhớ gọi hàm <k> lần với n = <n>.` | n=1,2 đều có 1 lời gọi; không chạy ways_naive để đếm |
| 3. Liệt kê | n nguyên 1–8 | `<k> cách: <cách 1>, ...`, nhánh pallet 1m trước | n=1: `1`; n=8: đúng 34 cách, không trùng |
| 4. Đo | n cố định 20,24,28 | Bảng ms của không nhớ và lru_cache | Xóa cache trước từng lượt đo, không đo lại trên cache đã nóng |
| 5. Thoát | Chuỗi `5` | `Đã lưu phương án xếp kho. Tạm biệt!` | Dừng vòng lặp |

Chiều dài ngoài khoảng hoặc không phải số nguyên: `Lỗi: Chiều dài phải là số nguyên từ 1 đến <giới hạn> mét`. Giới hạn tương ứng là 1000, 30, 8. Menu sai: `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.` Hàm nghiệp vụ trả dữ liệu, không input/print; parse_length và show_menu có sẵn được giữ nguyên.

## 2. Luồng chương trình

1. Lặp in menu, đọc lựa chọn dạng chuỗi.
2. Chọn 1: gọi parse_length với high=1000; ways chọn cache khi n≤400, vòng lặp khi n>400; định dạng kết quả theo ngưỡng 30 chữ số.
3. Chọn 2: đọc n≤30, gọi count_calls. Chọn 3: đọc n≤8, gọi layouts rồi nối các cách bằng dấu phẩy.
4. Chọn 4: tạo bảng bằng benchmark((20,24,28)); chọn 5: in lời chào và thoát.
5. ValueError được bắt tại menu, thêm tiền tố `Lỗi: ` rồi lặp tiếp; lựa chọn sai cũng lặp tiếp. EOF/Ctrl+C kết thúc gọn.

ways_naive và ways_cached dùng cơ sở W(1)=1, W(2)=2; n>2 trả W(n−1)+W(n−2). Mỗi lời gọi giảm n nên tiến về cơ sở. ways_loop giữ hai kết quả liền trước rồi cộng để lấy kết quả tiếp theo. layouts chọn pallet đầu 1m hoặc 2m và ghép đệ quy với cách xếp phần còn lại; hai nhóm có pallet đầu khác nhau nên không trùng.

## 3. Cây lời gọi và số lời gọi

Cây lời gọi ways_naive(5):

```text
W(5)
├── W(4)
│   ├── W(3)
│   │   ├── W(2) = 2
│   │   └── W(1) = 1
│   └── W(2) = 2
└── W(3)
    ├── W(2) = 2
    └── W(1) = 1
```

Cây có 9 lời gọi, kết quả 8. W(3) tính 2 lần, W(2) 3 lần, W(1) 2 lần. Không nhớ kết quả nên các cây con giống nhau bị dựng lại.

Đặt C(1)=C(2)=1; C(n)=1+C(n−1)+C(n−2). count_calls tính trực tiếp công thức này bằng đệ quy, không vòng lặp, không gọi ways_naive. Nếu F(1)=F(2)=1 thì C(n)=2F(n)−1.

| n | Số lời gọi |
|---|---|
| 10 | 109 |
| 20 | 13529 |
| 25 | 150049 |
| 30 | 1664079 |

Khi n lớn, tăng n thêm 1 làm số lời gọi tăng xấp xỉ φ=(1+√5)/2≈1,618 lần. ways_naive và count_calls có thời gian Θ(φ^n), call stack O(n). count_calls vẫn chậm theo cấp số nhân dù chỉ trả một số, nên menu giới hạn n≤30.

## 4. lru_cache, vòng lặp và số đo

Trong một lần tính từ cache rỗng, ways_cached chỉ thực thi thân hàm một lần cho mỗi n cần thiết; lời gọi trùng lấy kết quả đã nhớ. Với n≥3 có n trạng thái 1..n, O(n) phép cộng và O(n) mục cache. Lần sau cùng n đã có trong cache thì tra cứu O(1), nhưng đó không phải số đo cold cache ở bảng.

Cache không loại bỏ chuỗi gọi đầu tiên W(n)→W(n−1)→... nên stack vẫn O(n); n lớn vẫn có thể RecursionError. Theo đề, giữ CACHED_SAFE=400 và dùng vòng lặp cho 401..1000; không tăng giới hạn đệ quy. Vòng lặp dùng O(n) phép cộng, O(1) biến số nguyên và không có stack đệ quy. Nếu tính cả kích thước số nguyên Fibonacci tăng theo n, bộ nhớ các giá trị vòng lặp là O(n) bit, cache giữ tổng O(n²) bit; mô hình O(1)/O(n) ở trên là đếm số ô giá trị.

Liệt kê có W(n) chuỗi kết quả, mỗi chuỗi dài O(n), nên cần O(n·W(n)) thời gian và dung lượng đầu ra. Đây là lý do chỉ cho liệt kê n≤8, dù chỉ đếm thì xử lý được n=1000.

Phiên bản Python, máy đo: Python 3.12.10, Windows 10 build 19044, Intel Core i5-6300U @ 2.40 GHz. Đo ngày 06/12/2026 bằng `benchmark((20,24,28))`, number=1, dùng timeit. Với number>1, benchmark xóa cache ngoài phần bấm giờ trước từng lượt và trả trung bình ms/lần.

| n | Không nhớ (ms) | lru_cache (ms) |
|---|---|---|
| 20 | 3.409 | 0.0124 |
| 24 | 10.999 | 0.0134 |
| 28 | 92.357 | 0.0181 |

Số đo một lần chịu tải máy và độ phân giải đồng hồ, nhưng thể hiện rõ việc tránh các lời gọi trùng. Chọn cache cho dãy ngắn, vòng lặp cho dãy dài theo ngưỡng yêu cầu. Bộ kiểm tra đạt 7/7, gồm n=1000 trong 2 giây, đúng thứ tự 34 cách xếp n=8 và các thao tác menu sai.

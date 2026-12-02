# Phân tích và thiết kế: báo cáo cuối ca The Coffee House

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| 1. Ghi đơn | Số món 1–5 và số ly 1–20, đọc dạng chuỗi | `Đã ghi TCH0007: 2 ly Trà đào cam sả.` | `Lỗi: Món phải là số từ 1 đến 5`; `Lỗi: Số ly phải là số nguyên từ 1 đến 20` |
| 2. Báo cáo | Sổ đơn, top=3 | Tổng ly, số món, món bán chạy và số ly, 3 mã gần nhất mới trước | Sổ rỗng: `Ca này chưa có đơn nào.` |
| 3. Tra cứu | Mã đơn, bỏ khoảng trắng và không phân biệt hoa thường | `TCH0003: 3 ly Cà phê sữa đá.` | `Không tìm thấy đơn.` |
| 4. Đo | n = 5000, 10000, 20000 | Bảng ms/lần và tỉ lệ với kích thước trước | Chỉ dùng sổ giả lập riêng |
| 5. Thoát | Chuỗi `5` | `Đã chốt ca. Hẹn gặp lại!` | Kết thúc vòng lặp |

Menu chính sai: `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.` Mã mới là TCH + `len(orders)+1`, định dạng tối thiểu 4 chữ số. Kiểm tra món rồi số ly; chỉ append đơn khi cả hai hợp lệ, lỗi không làm đổi sổ.

Luồng chương trình: tạo bản sao sổ mẫu → lặp in menu và đọc chuỗi → gọi hàm của chức năng → in kết quả hoặc bắt ValueError → lặp tiếp; chọn 5 thì in lời chào và break. Ghi đơn luôn hỏi đủ món và số ly trước khi kiểm tra; EOF/Ctrl+C thoát gọn. Các hàm nghiệp vụ không nhập/in.

Đầu ra `report_fast(orders, top)` là `(tổng_ly, số_món, món_nhiều_ly_nhất, số_ly_món_đó, mã_gần_nhất)`. Sổ rỗng trả `(0, 0, None, 0, [])`; top=0 trả list mã rỗng, top>n trả đủ n mã mới trước. top theo hợp đồng là số nguyên không âm. Bằng tổng ly thì chọn món xuất hiện trước; không làm đổi sổ.

## 2. Các đoạn của report_slow

| Đoạn | Việc làm | Thao tác list | Số bước theo n, d | Big-O |
|---|---|---|---|---|
| Lập list món | Thu thập tên món theo lần đầu xuất hiện | `in` dò list, `drinks + [món]` sao chép | O(nd) phép dò, O(d²) phần tử sao chép | O(nd+d²), tương đương O(nd) khi d≤n |
| Tìm bán chạy | Với mỗi món, dò cả sổ và cộng ly | Hai vòng lặp | nd lượt so tên món | O(nd) |
| Tổng ly | Cộng số ly của mọi đơn | Duyệt list | n | O(n) |
| Đảo mã gần nhất | Chèn mã từng đơn vào đầu list | `insert(0, ...)` dịch các phần tử cũ | 0+1+...+(n−1) phần tử bị dịch | Θ(n²) |
| Cắt còn top | Bỏ mã cũ cuối list | `pop()` cuối list | max(0,n−top) lần | O(n) |

n là số đơn; d là số món khác nhau, d≤n; q=min(top,n). Khi d nhỏ cố định, đoạn chèn đầu list vẫn làm bản cũ bậc hai dù chỉ cần 3 mã. Nếu d cũng tăng theo n, các đoạn dò theo món cũng có thể đạt bậc hai. `pop()` cuối không phải nguyên nhân bậc hai.

## 3. Thiết kế report_fast

Dùng hai list song song: `drinks` giữ tên món theo lần đầu gặp, `cup_counts[i]` giữ tổng ly món `drinks[i]`. Mỗi đơn: cộng tổng ly; tìm tên bằng `index`, có thì cộng vào vị trí tương ứng, chưa có thì append tên và số ly. Việc tìm tên vẫn O(d), nhưng không dò lại toàn bộ n đơn cho từng món.

Duyệt list tổng ly theo thứ tự món xuất hiện, chỉ đổi món thắng khi số ly lớn hơn nghiêm ngặt (`>`), nên bằng nhau giữ món trước. Cuối cùng đi ngược trực tiếp từ đơn cuối để append tối đa q mã; không xây cả list đảo khi top=3.

```text
drinks = []; counts = []; total = 0
cho mỗi đơn:
    total += số_ly
    nếu tên_món đã có: cộng counts tại vị trí đó
    nếu chưa có: append tên_món; append số_ly
best = None; best_cups = 0
duyệt drinks theo thứ tự và cập nhật best chỉ khi counts lớn hơn best_cups
recent = []
duyệt tối đa top đơn từ cuối sổ: append mã vào recent
trả total, len(drinks), best, best_cups, recent
```

Với mẫu, `drinks = [Bạc xỉu, Trà đào cam sả, Cà phê sữa đá, Cold brew]`, số ly tương ứng `[3,4,3,1]`; tổng 11, món thắng Trà đào cam sả (4), recent `[TCH0006,TCH0005,TCH0004]`. Không dùng dict/set, không gọi bản cũ, không chèn đầu, không cộng list trong vòng lặp. Các list thống kê và recent đều mới, chỉ đọc sổ đầu vào.

## 4. Big-O và số đo

| Bản | Big-O thời gian | Bộ nhớ phụ |
|---|---|---|
| report_slow | O(nd+n²), tổng thể Θ(n²) do chèn đầu | O(n+d), gồm cả recent trước khi cắt |
| report_fast | O(nd+n+d+q); d cố định: O(n+q), tổng thể O(n); d=n: O(n²) | O(d+q) gồm thống kê và kết quả |

Không khẳng định bản mới luôn tuyến tính: đề cấm dict/set nên tìm món bằng list vẫn phụ thuộc d. Bộ dữ liệu lớn có d=30 cố định; đã đạt kiểm tra 200.000 đơn trong 2 giây, tổng 500.000 ly, 30 món và đúng 3 mã cuối.

Phiên bản Python, máy đo: Python 3.12.10, Windows 10 build 19044, Intel Core i5-6300U @ 2.40 GHz; ngày 02/12/2026. `benchmark((5000,10000,20000))`, `number=1`, top=3; tạo sổ trước khi bấm giờ và dùng cùng sổ cho hai bản.

| n | Bản cũ (ms) | Bản mới (ms) |
|---|---|---|
| 5.000 | 30.171 | 2.351 |
| 10.000 | 66.147 (x2.19) | 6.189 (x2.63) |
| 20.000 | 238.669 (x3.61) | 14.158 (x2.29) |

Đây là số đo một lần theo chức năng 4; tỉ lệ thực tế chịu nhiễu hệ thống và không bắt buộc trùng chính xác tỉ lệ lý thuyết.

## Nghiên cứu mở rộng

Cách đo thời gian đáng tin (có hỗ trợ AI, đã tự kiểm chứng bằng chạy `python nghien_cuu.py`): lấy hiệu hai lần `time.perf_counter()`, đồng hồ độ phân giải cao dùng đo khoảng thời gian, đơn vị giây; không dùng giá trị tuyệt đối làm giờ lịch. Tạo dữ liệu và in kết quả ngoài đoạn đo. [Tài liệu perf_counter](https://docs.python.org/3.12/library/time.html#time.perf_counter).

`timeit.repeat(repeat=5, number=10)` trả 5 thời gian, mỗi thời gian cho 10 lần gọi; chia 10 rồi đổi sang ms/lần. timeit mặc định tạm tắt garbage collector, nên điều kiện có thể khác phép đo riêng lẻ. Min phản ánh lần ít nhiễu, trung vị giảm ảnh hưởng ngoại lệ; một lần đo dễ sai lệch. [Tài liệu timeit](https://docs.python.org/3.12/library/timeit.html#timeit.Timer.repeat).

| Cách đo | Nhỏ nhất | Lớn nhất | Trung vị |
|---|---|---|---|
| 20 lần perf_counter | 31.590 ms | 95.306 ms | 44.849 ms |
| timeit.repeat | 60.350 ms/lần | 183.325 ms/lần | 121.415 ms/lần |

Giải thích kết quả thực nghiệm: cùng 50.000 đơn nhưng các lần đo khác nhau. Lịch CPU, tiến trình nền, cache và thay đổi tần số CPU có thể góp phần; phép thử này chưa tách riêng từng nguyên nhân. Các nhóm timeit chạy sau 20 lần đo riêng và lại chậm hơn, nên không thể kết luận timeit làm thuật toán nhanh hơn hoặc chậm hơn. Trung vị của timeit ở bảng là trung vị của 5 giá trị trung bình nhóm, không phải trung vị của 50 lần riêng. Nên chạy lại trên máy ít tải khi cần kết luận hiệu năng chính xác.

Nguồn đã đọc:

1. [Python 3.12 — time.perf_counter](https://docs.python.org/3.12/library/time.html#time.perf_counter).
2. [Python 3.12 — timeit, repeat và cách diễn giải](https://docs.python.org/3.12/library/timeit.html#timeit.Timer.repeat).

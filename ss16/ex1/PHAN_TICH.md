# Phân tích và thiết kế kiểm tra tài khoản cảnh báo VietinBank

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| 1. Kiểm tra giao dịch | Hai chuỗi gồm số tài khoản nhận và số tiền | Số có trong danh sách in `CHẶN: tài khoản <số> nằm trong danh sách cảnh báo`. Số khác in `Cho phép chuyển <tiền>đ tới <số>`, ví dụ `Cho phép chuyển 2.000.000đ tới 0071000123457` | Số có dấu cách hoặc gạch nối được chuẩn hóa. Số rỗng, sai độ dài hoặc có chữ in `Lỗi: Số tài khoản phải gồm 9 đến 14 chữ số`. Tiền dưới 10.000, âm, thập phân hoặc chứa chữ in `Lỗi: Số tiền phải là số nguyên từ 10000 trở lên` |
| 2. Thêm tài khoản cảnh báo | Chuỗi số tài khoản | `Đã thêm <số>. Danh sách có <n> tài khoản.` | Kiểm tra trùng sau khi chuẩn hóa. Nếu trùng in `Lỗi: Tài khoản đã có trong danh sách cảnh báo`. Số sai dạng báo lỗi như chức năng 1 |
| 3. Kiểm tra một lô | Chuỗi số tài khoản cách nhau bằng dấu phẩy | `Chặn <số bị chặn>/<tổng số>: <danh sách bị chặn>` theo thứ tự nhập. Nếu không chặn ai, phần danh sách in `không có` | Một mục sai dạng hoặc rỗng làm lô báo lỗi số tài khoản. Tài khoản lặp được tính theo từng mục. Lô lớn dùng `set` để tra từng số |
| 4. Đo tra cứu | Chọn `4`. Mỗi cấu hình tra 2.000 số trên danh sách có 10.000, 20.000 hoặc 40.000 tài khoản | Bảng `n \| list (ms) \| set (ms)` gồm ba dòng số đo | Dựng `list`, `set` và danh sách số cần tra trước khi tính giờ |
| 5. Thoát | Chọn `5` | `Đã đóng công cụ kiểm tra. Tạm biệt!` | Lựa chọn ngoài menu in `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.` rồi hiện lại menu |

## 2. Luồng chương trình

1. Lấy danh sách mẫu, chuẩn hóa mỗi số và đưa vào `set` một lần. Giữ số tài khoản dưới dạng chuỗi để các số `0` ở đầu vẫn còn.
2. In menu, đọc lựa chọn rồi nhập dữ liệu cho chức năng tương ứng.
3. Khi kiểm tra giao dịch, xác thực số tài khoản và số tiền, sau đó dùng `in` trên `set`. Khi thêm, chỉ chèn số đã chuẩn hóa nếu số đó chưa có.
4. Khi kiểm tra lô, tách chuỗi ở dấu phẩy, chuẩn hóa và tra lần lượt. Thêm số bị chặn vào cuối danh sách kết quả để giữ thứ tự nhập.
5. Khi đo, dùng chung các số cần tra cho hai cấu trúc. Menu in thông báo hoặc bắt `ValueError` để in lỗi rồi nhận lựa chọn mới. Chọn `5` thì kết thúc.

## 3. Số đo trên máy của bạn

Máy đo dùng Windows 11 Pro, AMD Ryzen 5 7500F và CPython 3.15.2. Mỗi dòng dùng 2.000 số vắng mặt để thấy rõ chi phí duyệt hết `list`. Dữ liệu được tạo trước khi gọi `timeit.repeat`. Mỗi cách đo ba lượt và lấy lượt nhanh nhất. Tỉ lệ được tính từ kết quả chưa làm tròn.

| n | list (ms) | set (ms) | Tỉ lệ list so với dòng trước | Tỉ lệ set so với dòng trước |
|---:|---:|---:|---:|---:|
| 10.000 | 156,5112 | 0,0250 | | |
| 20.000 | 314,8032 | 0,0229 | 2,01 lần | 0,92 lần |
| 40.000 | 644,1542 | 0,0287 | 2,05 lần | 1,25 lần |

Bài kiểm tra lô lớn cho kết quả 66.667 tài khoản bị chặn trên 100.000 số được tra. Toàn bộ mục kiểm tra lô, gồm bước dựng danh sách cảnh báo 200.000 số, mất khoảng 0,104 giây.

## 4. Big-O của in trên list và set

Gọi `n` là số tài khoản trong danh sách và `q` là số lượt tra. Các tài khoản hợp lệ dài tối đa 14 chữ số.

| Cấu trúc | Một lần `in` | `q` lần `in` | Lý do |
|---|---|---|---|
| `list` | O(n) xấu nhất | O(q × n) xấu nhất | Duyệt lần lượt. Số vắng mặt hoặc nằm cuối khiến phải kiểm tra đủ `n` mục |
| `set` | O(1) trung bình | O(q) trung bình | Tính giá trị băm để tìm vị trí kiểm tra. Nếu có nhiều va chạm, trường hợp xấu nhất vẫn có thể lên O(n) cho một lần tra |

Dựng `set` ban đầu mất O(n) thời gian trung bình và O(n) bộ nhớ. Chi phí này thực hiện một lần, rồi dùng cùng `set` cho các lần tra sau.

## 5. Kết luận gửi ban quản lý

Nên lưu danh sách cảnh báo bằng `set`. Trong phép đo, khi `n` gấp đôi, thời gian của `list` tăng khoảng hai lần. Thời gian của `set` dao động quanh 0,02–0,03 ms cho cùng 2.000 số. Việc chuẩn hóa số tài khoản trước khi tra và thêm cũng bảo đảm các cách nhập khác nhau được xử lý như cùng một tài khoản.

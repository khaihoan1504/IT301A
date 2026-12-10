# Phân tích và thiết kế: lệnh chờ Agribank

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| 1. Xem lệnh | OrderLine hiện tại, mỗi node chứa tuple (mã, tài khoản nhận, tiền) | Mỗi lệnh: `<mã> \| <tài khoản> \| <tiền>`; cuối: `Tổng: <n> lệnh, <tổng tiền>` | Rỗng có tổng 0 lệnh, 0đ; chỉ đọc, không lấy lệnh ra |
| 2. Nhập lệnh | Hai chuỗi tài khoản và tiền | `Đã nhập LC0005: 5.000.000đ. Còn 5 lệnh chờ.`; submit trả tuple mới | Tài khoản sai: `Lỗi: Số tài khoản phải gồm 13 chữ số`; tiền sai: `Lỗi: Số tiền phải là số nguyên từ 10.000 đến 500.000.000` |
| 3. Xử lý | Chuỗi k nguyên dương | Từng dòng `Đã xử lý <mã>: <tiền>`; cuối `Còn <n> lệnh chờ.`; process trả list các tuple đã lấy | k sai: `Lỗi: Số lệnh phải là số nguyên dương`; hết lệnh: `Lỗi: Không có lệnh chờ xử lý`; k>size thì xử lý hết |
| 4. Đo | n=10000,20000,40000; không lấy dữ liệu từ hàng chờ nghiệp vụ | Bảng ms lấy hết bằng hai cách; bộ nhớ mỗi ô list và node | Dữ liệu phải dựng mới ngoài phần đo ở mọi lượt, vì đo xong danh sách đã rỗng |
| 5. Thoát | Chuỗi `5` | `Agribank cảm ơn quý khách!` | Thoát vòng lặp |

Menu sai: `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.` Các hàm nghiệp vụ không input/print; giao tiếp nằm trong main.py. Giữ nguyên Node, money, make_line và show_menu có sẵn. Tài khoản được strip và giữ kiểu chuỗi để không mất chữ số 0 đầu, phải có đúng 13 chữ số ASCII. Tiền hợp lệ là số nguyên trong đoạn đóng 10000..500000000; chỉ cấp mã và thêm node sau khi kiểm tra hết, nên dữ liệu sai không thay size, issued hoặc các liên kết.

Mã là LC + issued định dạng tối thiểu 4 chữ số. issued chỉ tăng khi submit thành công, không giảm khi xử lý; không dùng size làm số mã. Bẫy lấy hết rồi nhập tiếp: mã mẫu LC0001..LC0004, nhập LC0005 rồi lấy hết; lệnh mới tiếp theo là LC0006.

## 2. Luồng chương trình

1. make_line tạo 4 lệnh mẫu; lặp in menu và đọc lựa chọn dạng chuỗi.
2. Chọn 1: đi từ head theo next để in từng lệnh, pending_total duyệt tính tổng. Chọn 2: hỏi đủ tài khoản và tiền rồi gọi submit, in tuple được trả về.
3. Chọn 3: kiểm tra k trước, sau đó kiểm tra còn lệnh; gọi remove_first tối đa min(k,size) lần, giữ các lệnh đã xử lý trong list kết quả. Danh sách đang chờ vẫn là liên kết đơn, list chỉ là kết quả trả về hoặc dữ liệu đối chứng benchmark.
4. Chọn 4: gọi bench_drain và memory_per_item; chọn 5: in lời chào và break. Bắt ValueError ở menu, thêm tiền tố `Lỗi: ` rồi lặp. EOF/Ctrl+C kết thúc gọn.

add_last tạo một node, rỗng thì head=node, ngược lại tail.next=node, sau đó tail=node và tăng size. remove_first lưu value ở head, dời head sang head.next, giảm size; nếu head=None thì tail=None. Rỗng báo đúng `IndexError("danh sách rỗng, không có phần tử để lấy")`. Cả hai không có vòng lặp, không dùng list lưu lệnh.

Bất biến: size là số node đi tới được từ head; head là lệnh nhập sớm nhất chưa xử lý; tail là node cuối và tail.next=None; rỗng thì hai đầu None. pending_total chỉ duyệt, không sửa dữ liệu. Với mẫu tổng 138250000; sau nhập 5000000 và xử lý hai lệnh đầu 2500000,15000000 thì còn 3 lệnh, tổng 125750000.

## 3. Thời gian

| Thao tác | list | Danh sách liên kết | Lý do |
|---|---|---|---|
| Lấy một phần tử ở đầu | O(n), phải dời n−1 tham chiếu | O(1), đổi head và có thể tail | List giữ phần tử liền nhau; liên kết đơn chỉ cần bỏ node đầu |
| Lấy hết n phần tử | Θ(n²) | Θ(n) | List dời (n−1)+(n−2)+...+0=n(n−1)/2 tham chiếu; liên kết đơn lấy O(1) mỗi lần |

Với 40000 phần tử, list phải dời 799980000 tham chiếu. remove_first gọi đúng 40000 lần, không tìm lại phần tử. add_last O(1), pending_total và xem hàng chờ O(n); process với q=min(k,n) có thời gian O(q), bộ nhớ O(q) cho kết quả.

Phiên bản Python, máy đo: Python 3.15.0, Windows 10 build 19044, Intel Core i5-6300U @ 2.40 GHz; ngày 10/12/2026. Chạy `bench_drain((10000,20000,40000), number=5)`, lấy trung bình 5 lượt, đơn vị ms/lượt. Mỗi lượt dựng sẵn cả list và OrderLine mới; chỉ hàm lấy hết từ đầu nằm trong timeit. Không đo tạo node, không tái dùng hàng chờ đã bị lấy hết ở lượt trước.

| n | pop(0) (ms) | remove_first (ms) |
|---|---|---|
| 10.000 | 8.24356 | 2.49908 |
| 20.000 | 34.23168 (x4.15) | 5.65632 (x2.26) |
| 40.000 | 171.76782 (x5.02) | 12.89506 (x2.28) |

Khi n gấp đôi, số tham chiếu phải dời của list tăng gần 4 lần; số lần bỏ đầu của danh sách liên kết tăng 2 lần. Số đo trên có nhiễu tải máy/cấp phát nên không bắt buộc đúng 4 và 2; xu hướng phù hợp phân tích chi phí. Tốc độ thực tế còn chịu ảnh hưởng việc pop(0) dời dữ liệu bằng mã nền còn remove_first gọi phương thức Python.

## 4. Bộ nhớ

Đo sau khi benchmark đã tạo nhiều node, theo đúng công thức đề, không tính bộ nhớ giá trị tuple bên trong:

```text
ô list = (getsizeof([0]*1000) − getsizeof([])) / 1000 = 8 byte
node   = getsizeof(sample) + getsizeof(sample.__dict__)
       = 48 + 88 = 136 byte
```

Mỗi ô list chỉ là một tham chiếu; công thức đã trừ phần đầu cố định của list. Node là một đối tượng Python, cần phần đầu đối tượng, vùng lưu thuộc tính (__dict__), tham chiếu value và next, nên lớn hơn một ô list. Không thay Node bằng lớp có slots vì bài yêu cầu đo cả __dict__ trên lớp đã cho. Kích thước đối tượng/dictionary phụ thuộc phiên bản và cách cấp phát, nên cần đo trên máy thay vì chép số 152 byte trong ví dụ đề.

Với 40000 lệnh, ước lượng vùng lưu tham chiếu/node:

- List: 40000×8 = 320000 byte.
- Node: 40000×136 = 5440000 byte.
- Chênh lệch: 5120000 byte / 1024 = **5000 KiB**, khoảng 4.88 MiB; node gấp 17 lần một ô tham chiếu list theo phép đo này.

Đây là so sánh nông theo công thức đề, chưa tính các tuple lệnh, chuỗi mã/tài khoản, số tiền và phần đầu chung của OrderLine/list. Không được hiểu đây là tổng RAM của cả dữ liệu nghiệp vụ; payload được giữ bằng tham chiếu trong cả hai cách.

## 5. Kết luận

Chọn danh sách liên kết cho hàng chờ này vì nhập cuối/lấy đầu liên tục đều O(1), lấy hết n lệnh tuyến tính và không dời lại những lệnh còn chờ. Đánh đổi là bộ nhớ node lớn hơn và cấp phát nhiều đối tượng. Giữ issued độc lập với size để thứ tự cấp mã không bị lặp khi hàng chờ rỗng.

Đã chạy `python kiem_tra.py` bằng Python 3.15, đạt **5/5 mục**, gồm cấu trúc head/tail/size khi hết lệnh và nhập lại, thông báo lỗi chính xác, xử lý đúng thứ tự, so sánh hiệu năng tăng gần tuyến tính, bộ nhớ đo thật và menu với dữ liệu sai. Các hàm được ghi Có sẵn và bộ kiểm tra gốc được giữ nguyên.

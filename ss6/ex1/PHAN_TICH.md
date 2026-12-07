# Phân tích và thiết kế: dọn danh sách đơn tại chỗ

## 1. Input / Output

| Hàm | Đầu vào (kiểu dữ liệu) | Trả về khi hợp lệ | Trả về trong các bẫy |
|---|---|---|---|
| `remove_cancelled` | orders: list tuple (mã, trạng thái), các phần tử theo thời gian tăng dần | Số nguyên là số đơn bị xóa; sửa chính list đầu vào, giữ thứ tự đơn còn lại | Rỗng/không hủy: 0; toàn hủy: xóa hết; nhận CANCELLED, cancelled có khoảng trắng, Cancelled qua is_cancelled |
| `keep_last` | orders: list; k: số nguyên | Số nguyên là số đơn cũ bị bỏ; chỉ giữ k đơn cuối theo đúng thứ tự | k≥len: trả 0, không sửa; k≤0: xóa hết; list rỗng: trả 0 |
| `cleanup_message` | orders như trên, k nguyên | Chuỗi `Đã xóa <a> đơn hủy, bỏ <b> đơn cũ, còn <c> đơn.`; list đã dọn | Luôn loại đơn hủy trước khi giữ k đơn; các bẫy được xử lý bởi hai hàm trên |

is_cancelled có sẵn được giữ nguyên. Các hàm nghiệp vụ không nhập/in; đoạn chạy thử ở cuối loc_don.py giữ nguyên. Đối tượng list phải giữ nguyên để các biến/màn hình cùng tham chiếu nhìn thấy kết quả mới.

## 2. Bản cũ: vì sao bỏ sót, số tham chiếu phải dịch

Bản cũ giả định duyệt `for order in orders` rồi `orders.remove(order)` nếu đơn hủy. Dùng mã đơn để viết gọn ví dụ 7 đơn của đề:

| Bước | Chỉ số iterator | Đơn đọc | Hành động và list sau bước | Tham chiếu dịch |
|---|---|---|---|---|
| 1 | 0 | GF1 | Giữ, [GF1,GF2,GF3,GF4,GF5,GF6,GF7] | 0 |
| 2 | 1 | GF2 | Xóa GF2, [GF1,GF3,GF4,GF5,GF6,GF7] | 5 |
| 3 | 2 | GF4 | Giữ; GF3 vừa bị dồn về chỉ số 1 nên đã bị bỏ qua | 0 |
| 4 | 3 | GF5 | Giữ | 0 |
| 5 | 4 | GF6 | Xóa GF6, [GF1,GF3,GF4,GF5,GF7] | 1 |
| 6 | 5 | — | Iterator kết thúc vì list hiện dài 5 | 0 |

Thực chạy bản cũ xóa 2, bỏ sót GF3, dịch tổng **6 tham chiếu**. Ngoài dịch, remove còn dò lại từ đầu để tìm phần tử: trong ví dụ cần 2+5=7 phép so tuple để tìm hai đơn bị xóa. Với m lần xóa trong n đơn, chi phí có thể O(nm), xấu nhất Θ(n²). Duyệt phía ngoài một lần không làm các thao tác tìm/dồn phía trong thành O(1).

## 3. Cách dọn một lượt; chạy tay ví dụ

Giữ size ban đầu, read_index lần lượt đọc 0..size−1, write_index là vị trí tiếp theo để ghi đơn được giữ. Nếu đơn không hủy, gán orders[write_index]=orders[read_index], tăng write_index. Nếu hủy, chỉ tăng chỉ số đọc. Khi đọc hết, `del orders[write_index:]` bỏ phần đuôi dư một lần.

Bất biến: trước mỗi bước, orders[:write_index] chứa đúng các đơn không hủy đã đọc, cùng thứ tự. write_index≤read_index nên ghi không đè lên phần tử chưa đọc. Không gọi remove/pop/insert, không tạo list kết quả trung gian.

| Bước | Chỉ số đọc | Chỉ số ghi | List |
|---|---|---|---|
| Ban đầu | — | 0 | [GF1,GF2,GF3,GF4,GF5,GF6,GF7] |
| Giữ GF1 | 0 | 1 | [GF1,GF2,GF3,GF4,GF5,GF6,GF7] |
| Bỏ GF2 | 1 | 1 | Không ghi |
| Bỏ GF3 | 2 | 1 | Không ghi |
| Giữ GF4 | 3 | 2 | [GF1,GF4,GF3,GF4,GF5,GF6,GF7] |
| Giữ GF5 | 4 | 3 | [GF1,GF4,GF5,GF4,GF5,GF6,GF7] |
| Bỏ GF6 | 5 | 3 | Không ghi |
| Giữ GF7 | 6 | 4 | [GF1,GF4,GF5,GF7,GF5,GF6,GF7] |
| Cắt đuôi | — | 4 | [GF1,GF4,GF5,GF7], trả 7−4=3 |

Trong trạng thái trung gian có thể có tham chiếu trùng trong đuôi; chỉ đoạn trước write_index là kết quả đã hoàn thành. Cắt đuôi r phần tử cần O(r) thao tác giải phóng tham chiếu, không dịch phần sống ở đầu. Vì r≤n, cộng với n lượt đọc vẫn là O(n).

Nếu viết `orders = [o for o in orders if not is_cancelled(o[1])]`, chỉ biến cục bộ được gán list mới. Đã kiểm chứng: list lọc `is` list gốc là False; biến bên ngoài vẫn có đủ 7 đơn. Cách gán `orders[:] = ...` trước đây giữ được identity nhưng vẫn tạo list lọc O(n); bản chỉ số đọc/ghi hiện tại đáp ứng trực tiếp thiết kế của bài.

## 4. keep_last có ghi đè không

Nếu k≥n, trả 0 ngay. Nếu k≤0, cắt toàn bộ list. Còn 0<k<n, đặt start_index=n−k, với j từ 0 tới k−1 gán `orders[j]=orders[start_index+j]`, rồi xóa orders[k:].

Không ghi đè nguồn chưa đọc: start_index>0 nên vị trí nguồn start_index+j luôn lớn hơn vị trí ghi j; nguồn của bước kế tiếp còn lớn hơn nữa. Việc dời phải thực hiện từ trái sang phải. Ví dụ sau lọc là [GF1,GF4,GF5,GF7], k=3: lần lượt ghi GF4 vào 0, GF5 vào 1, GF7 vào 2, rồi cắt đuôi; còn [GF4,GF5,GF7]. Với k=0 không dùng lát `[-0:]` vì nó là toàn list.

## 5. Bộ dữ liệu thử

| Dữ liệu | Kết quả mong đợi | Kết quả chạy thật |
|---|---|---|
| 7 đơn mẫu, k=3 | Xóa 3 hủy, bỏ 1 cũ, còn GF4/GF5/GF7 | Đúng: thông báo `Đã xóa 3 đơn hủy, bỏ 1 đơn cũ, còn 3 đơn.` |
| [(A,DONE),(B,PENDING)], k=5 | Xóa 0, bỏ 0, giữ cả hai | Đúng, còn A/B |
| [(A,CANCELLED),(B," cancelled ")], k=3 | Xóa 2, bỏ 0, list rỗng | Đúng, [] |
| [], k=3 | Xóa 0, bỏ 0, còn 0 | Đúng, [] |
| [(A,DONE),(B,DONE)], k=2 | Giữ nguyên, bỏ 0 | Đúng, còn A/B |
| [(A,DONE),(B,DONE)], k=0 | Xóa 0 hủy, bỏ 2 cũ | Đúng, [] |
| [(A,DONE),(B,DONE)], k=−4 | Xóa 0 hủy, bỏ 2 cũ | Đúng, [] |
| [(A,DONE),(B,DONE),(C,DONE)], k=1 | Bỏ 2, chỉ còn C | Đúng, [C] |
| 200000 đơn, mỗi k chia hết 3 là hủy; giữ 1000 | Xóa 66667, bỏ 132333, đầu GF198500, cuối GF199999 | Đúng; thao tác cleanup đo riêng 0.077386 giây |

Các kỳ vọng được xác định trước khi chạy các ca. Mọi ca đã kiểm tra biến alias `is` orders là True. Đã chạy đúng Python 3.15.0 của VS Code, `python -m pytest test_loc_don.py -q`: **7 passed**; test lớn bao gồm cả tạo dữ liệu trong giới hạn 1 giây. `python loc_don.py` in đúng 4 dòng của README. Số đo riêng ngày 07/12/2026, không tính tạo dữ liệu, Intel Core i5-6300U @ 2.40 GHz, Windows 10.

## 6. Độ phức tạp

| Cách | Thời gian | Bộ nhớ phụ |
|---|---|---|
| Bản cũ duyệt và remove | O(nm), xấu nhất Θ(n²), còn có thể bỏ sót | O(1) biến trạng thái |
| remove_cancelled | Θ(n) lượt đọc và cắt tối đa n tham chiếu | O(1) biến trạng thái, không tạo list lọc |
| keep_last | k≥n: O(1); k<n: O(max(k,0)) lần dời cộng O(n−max(k,0)) lần xóa, tổng O(n) | O(1) biến trạng thái, không tạo lát cắt kết quả |
| cleanup_message | O(n), xử lý hai lượt tuyến tính | O(1) biến trạng thái và chuỗi kết quả |

Đây là phân tích bộ nhớ phụ ở mức thuật toán; thao tác builtin del/thu hồi vùng nhớ có chi tiết triển khai riêng. Trạng thái đơn có độ dài nhỏ; nếu tính chuỗi trạng thái dài tùy ý, strip/upper có chi phí theo độ dài trạng thái.

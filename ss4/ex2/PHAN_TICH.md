# Phân tích và thiết kế: kế hoạch tiết kiệm Heo đất MoMo

## 1. Input / Output và các bẫy

Đầu vào bốn hàm nghiệp vụ được biểu diễn bằng số nguyên đồng: balance là số dư, goal là mục tiêu, monthly là mức góp tháng đầu, step là mức tăng mỗi tháng. LIMIT_MONTHS có sẵn là 600. Tháng k có mức góp dự kiến monthly+(k−1)×step; số thực góp là max(0,mức dự kiến), nên tháng nghỉ vẫn được đếm nhưng không làm giảm số dư.

| Hàm | Trả về khi hợp lệ | Trường hợp biên |
|---|---|---|
| savings_schedule(balance, goal, monthly, step) | List tuple (tháng, số dư cuối tháng), từ 1 đến tháng đầu đạt goal | Đã đủ: []; không đạt sau tháng 600: None; đúng tháng 600: vẫn trả lịch |
| months_needed(balance, goal, monthly, step) | Số nguyên là độ dài lịch | Đã đủ: 0; lịch None: None |
| plan_message(balance, goal, monthly, step) | Chuỗi tóm tắt số tháng, tiền góp tháng cuối và số dư cuối | Dữ liệu sai, đủ từ đầu, không khả thi: các chuỗi dưới đây |
| money(amount), có sẵn | Chuỗi số tiền có dấu chấm, có dấu trừ nếu âm | 0 thành "0"; 1000000 thành "1.000.000" |

Hai hàm tính lịch/số tháng dùng dữ liệu hợp lệ theo bối cảnh (goal>0, balance≥0); plan_message kiểm tra dữ liệu trước khi gọi lịch. Đề không quy định trả thông báo lỗi từ hai hàm tính, nên chúng chỉ trả lịch/số tháng/None.

| Tình huống | Lịch / số tháng | Thông báo |
|---|---|---|
| balance=1000000, goal=5000000, monthly=800000, step=0 | 5 tháng; số dư cuối 5000000 | `Cần 5 tháng, tháng cuối góp 800.000đ, số dư 5.000.000đ.` |
| balance=0, goal=10000000, monthly=500000, step=100000 | 11 tháng; góp cuối 1500000; dư 11000000 | `Cần 11 tháng, tháng cuối góp 1.500.000đ, số dư 11.000.000đ.` |
| balance≥goal>0 | [], 0 | `Đã đủ mục tiêu.` |
| 0, 3000000, −200000, 100000 | Tháng 1–3 nghỉ; tháng 11 đạt 3600000 | `Cần 11 tháng, tháng cuối góp 800.000đ, số dư 3.600.000đ.` |
| 0, 5000000, 0, 0 | None, None, dừng sau 600 tháng | `Không đạt mục tiêu trong 600 tháng, hãy tăng mức góp.` |
| 0, 60000000, 100000, 0 | Đúng 600 tháng, đạt | `Cần 600 tháng, tháng cuối góp 100.000đ, số dư 60.000.000đ.` |
| 0, 500000000, 100000, 0 | Cần 5000 tháng nếu không giới hạn, nên trả None | `Không đạt mục tiêu trong 600 tháng, hãy tăng mức góp.` |
| 0, 1000000000000, 1000, 0 | None trong tối đa 600 lượt, không đợi tới mục tiêu | `Không đạt mục tiêu trong 600 tháng, hãy tăng mức góp.` |
| goal≤0 hoặc balance<0 | plan_message trả lỗi trước khi gọi lịch | `Dữ liệu không hợp lệ.` |

Ví dụ lịch: savings_schedule(0,2000000,500000,100000) trả `[(1,500000),(2,1100000),(3,1800000),(4,2600000)]`. Lịch ghi tháng đầu tiên đạt mục tiêu rồi dừng, không cắt tiền góp chỉ để vừa đủ goal.

## 2. Thiết kế và lựa chọn vòng lặp

### savings_schedule

```text
nếu balance>=goal: trả []
schedule=[]
cho month từ 1 tới 600, kể cả 600:
    contribution=max(0, monthly+(month−1)×step)
    balance += contribution
    append (month,balance) vào schedule
    nếu balance>=goal: trả schedule
trả None
```

Bất biến: trước vòng tháng k, balance là số dư cuối tháng k−1 và schedule chứa đúng các tháng 1..k−1. Cập nhật bằng tiền thực góp rồi append tạo đúng tháng k. Kiểm tra đạt ngay sau cập nhật bảo đảm trả ở tháng đầu đạt; số tháng vòng lặp tăng đều, nên dừng sau tối đa 600 lượt kể cả khi góp 0 mãi. Kiểm tra đạt nằm trong vòng, trước trả None, nên không loại nhầm trường hợp đạt đúng tháng 600.

Chọn vòng lặp để trạng thái tháng, số dư và lịch rõ ràng, không cần 600 frame đệ quy. Nếu viết đệ quy theo tháng, cơ sở phải gồm: đã đủ thì trả lịch; hết 600 tháng mà chưa đủ thì None. Mỗi lời gọi tăng tháng hoặc giảm số tháng còn lại, không dựa vào số dư luôn tăng vì có tháng nghỉ. Cách đệ quy kiểm tra cơ sở ở đầu lời gọi có thể cần tới 601 frame kể cả cơ sở; đệ quy đuôi vẫn tiêu tốn stack trong Python. Với giới hạn này vòng lặp dễ bảo trì hơn, đặc biệt khi số tháng tăng sau này.

### months_needed

Gọi savings_schedule đúng một lần. Nếu lịch là None thì trả None, ngược lại trả len(lịch), kể cả list rỗng cho 0 tháng. Không có vòng lặp hoặc đệ quy riêng và không chép lại công thức tính lịch; dùng lại thuật toán vòng lặp nên không tăng độ sâu stack theo số tháng.

### plan_message

1. Nếu goal≤0 hoặc balance<0, trả `Dữ liệu không hợp lệ.`.
2. Gọi savings_schedule đúng một lần; None thì báo không đạt trong 600 tháng, [] thì báo đã đủ.
3. Lấy tháng và số dư từ tuple cuối. Tiền góp cuối = số dư cuối − số dư tháng trước; nếu chỉ có 1 tháng thì trừ số dư ban đầu. Như vậy dùng lại lịch, không tính lại tiến trình góp.
4. Dùng money cho tiền góp và số dư rồi trả chuỗi theo mẫu.

Không cần đệ quy riêng vì chỉ là phân loại kết quả và định dạng. Hai hàm sau dùng trực tiếp savings_schedule theo yêu cầu, tránh tính lịch hai lần qua months_needed rồi savings_schedule.

### Hàm money có sẵn

Giữ nguyên mã. Ba câu hỏi kiểm tra: (1) amount không âm và nhỏ hơn 1000 thì trả str(amount); (2) số âm chuyển sang đối số dương một lần, số lớn chia nguyên cho 1000 nên số nhóm giảm; (3) ghép kết quả của money(amount//1000), dấu chấm và nhóm cuối đủ 3 chữ số, luôn return. Với số không âm có g nhóm nghìn thì độ sâu g; số âm thêm một frame. Số lớn tùy ý có thể làm money sâu hơn, nhưng trong dữ liệu mẫu và kiểm tra chỉ cần ít frame.

## 3. Chạy tay bẫy 2: bốn tháng đầu

balance=0, goal=3000000, monthly=−200000, step=100000.

| Tháng | Mức góp dự kiến | Có góp? | Số thực góp | Số dư cuối tháng |
|---|---|---|---|---|
| 1 | −200000 | Không | 0 | 0 |
| 2 | −100000 | Không | 0 | 0 |
| 3 | 0 | Không | 0 | 0 |
| 4 | 100000 | Có | 100000 | 100000 |

Các tháng 5..10 góp lần lượt 200000..700000, số dư cuối tháng 10 là 2800000. Tháng 11 góp 800000, số dư 3600000, đạt mục tiêu và dừng. Đã tính đầy đủ ba tháng nghỉ.

## 4. Độ phức tạp và kiểm chứng

Gọi m là số tháng đã xét, tối đa 600; nếu không đạt, m=600. Với đã đủ từ đầu, thời gian và bộ nhớ O(1).

| Hàm | Thời gian | Bộ nhớ phụ, gồm lịch và call stack |
|---|---|---|
| savings_schedule | O(m) | O(m) cho lịch; stack O(1) |
| months_needed | O(m), len(list) là O(1) | O(m) do dùng lại lịch, dù chỉ trả số tháng |
| plan_message | O(m) với độ dài số tiền được giới hạn | O(m) do lịch; không có stack O(m) |

Phân tích theo m coi số học và định dạng tiền trong phạm vi dữ liệu bài là hằng số. Nếu xét số tiền dài tùy ý, money thêm chi phí phụ thuộc số chữ số; đệ quy của money có stack O(g), nối chuỗi ở mỗi mức có thể sao chép tổng O(g²) ký tự với g nhóm nghìn. Việc dùng lại lịch đánh đổi bộ nhớ O(m) để không lặp lại logic; m≤600 nên phù hợp.

Đã chạy `python kiem_tra.py`: đạt 5/5 mục, gồm dữ liệu không đạt rất lâu phải dừng trong 2 giây và đúng biên tháng 600. `python ke_hoach.py` in đủ 8 dòng đúng README. money và đoạn chạy thử có sẵn được giữ nguyên.

## 5. Nghiên cứu mở rộng: giới hạn đệ quy

Phần nghiên cứu có hỗ trợ AI, đã tự kiểm chứng bằng `python nghien_cuu.py`.

`sys.getrecursionlimit()` đọc giới hạn độ sâu stack của Python; `sys.setrecursionlimit(n)` đổi giới hạn. Cơ chế này ngăn đệ quy vô hạn làm tràn stack C. Giới hạn an toàn phụ thuộc nền tảng; đặt quá cao có thể khiến tiến trình crash do tràn stack hoặc cạn tài nguyên trước khi kịp báo RecursionError. Nâng giới hạn không làm đệ quy vô hạn trở thành thuật toán đúng. [Tài liệu Python — sys](https://docs.python.org/3.12/library/sys.html#sys.setrecursionlimit).

Script chạy mỗi cấu hình trong tiến trình con, tìm nhị phân độ sâu lớn nhất thành công và xác nhận độ sâu kế tiếp báo RecursionError. Hàm descend(d) có d bước gọi xuống và d+1 frame của chính nó; các frame bên ngoài cũng chiếm giới hạn. Kết quả đo ngày 03/12/2026 trên Python 3.12.10, Windows 10 build 19044, Intel Core i5-6300U:

| Thiết lập | getrecursionlimit() | Đối số d lớn nhất chạy được | Số frame descend đồng thời |
|---|---|---|---|
| Mặc định | 1000 | 996 | 997 |
| setrecursionlimit(5000) | 5000 | 4996 | 4997 |

Đây là giới hạn quan sát cho hàm và vị trí gọi trong script, không phải cam kết mọi hàm đều đệ quy được đúng số đó. Nếu kế hoạch tăng lên 5000 tháng, giữ vòng lặp và đổi LIMIT_MONTHS thành 5000; không cần tăng giới hạn đệ quy. Đồng thời cập nhật câu báo giới hạn trong plan_message và các kiểm tra liên quan để phù hợp yêu cầu mới; phiên bản hiện tại giữ đúng thông báo 600 tháng của đề.

Nguồn đã đọc:

1. [Python 3.12 — sys.getrecursionlimit](https://docs.python.org/3.12/library/sys.html#sys.getrecursionlimit).
2. [Python 3.12 — sys.setrecursionlimit](https://docs.python.org/3.12/library/sys.html#sys.setrecursionlimit).

# Phân tích và thiết kế: đổi tiền mới Vietcombank

## 1. Input / Output

| Chức năng | Dữ liệu nhập | Kết quả hợp lệ | Các bẫy |
|---|---|---|---|
| 1. Ít tờ nhất | Chuỗi tiền nguyên, bội 10000, từ 10000 tới 3000000 | `Đổi: <số tờ> tờ <mệnh giá>, ...`, bỏ mục 0 tờ; ghi tiền vào lịch sử | Sai tiền: thông báo bên dưới; thất bại không ghi lịch sử |
| 2. Số cách đổi | Menu phụ 1/2 rồi tiền | `Có <k> cách đổi <tiền>.` | Menu phụ sai: `Lựa chọn không hợp lệ.`; chỉ đếm tổ hợp, không tính thứ tự tờ |
| 3. Lịch sử phiên | Không nhập thêm | Mỗi lượt thành công của chức năng 1: `Đã đổi: <tiền>` theo thứ tự phát sinh | Rỗng: `Chưa có lượt đổi nào.`; chức năng 2 chỉ đếm nên không ghi lịch sử |
| 4. Đo | 500000,1000000,1500000 cố định | Bảng ms cho hai giải pháp | Dữ liệu riêng, không ghi lịch sử |
| 5. Thoát | Chuỗi `5` | `Chúc mừng năm mới! Hẹn gặp lại.` | Dừng vòng lặp |

Tiền được định dạng bằng money, ví dụ `500.000đ`. Nhập tiền sai in `Lỗi: Số tiền phải là bội của 10.000đ, từ 10.000đ đến 3.000.000đ`. Menu chính sai in `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.` Giữ nguyên parse_amount, money và show_menu có sẵn.

Hàm đếm nhận amount nguyên đồng và chỉ số i để xét DENOMS[i:]; 0 đồng có 1 cách (không lấy tờ nào), tiền âm hoặc đã hết mệnh giá nhưng còn tiền có 0 cách. Với tiền đúng miền bài, 10000 có 1 cách, 20000 có 2, 30000 có 2 chứ không tính 20000+10000 và 10000+20000 thành hai cách.

## 2. Luồng chương trình

Khởi tạo history=[]; lặp in menu và đọc lựa chọn dạng chuỗi. Chọn 1 đọc/kiểm tra tiền, gọi fewest_notes, in phương án rồi append tiền vào history. Chọn 2 kiểm tra menu phụ trước khi hỏi tiền, gọi hàm đếm được chọn rồi in. Chọn 3 in lịch sử; chọn 4 dùng benchmark; chọn 5 in lời chào và break. Bắt ValueError ở menu và thêm `Lỗi: `, tiếp tục vòng lặp. EOF/Ctrl+C kết thúc gọn. Nghiệp vụ không input/print.

## 3. Hai giải pháp đếm

### Giải pháp 1: đệ quy dùng hoặc bỏ mệnh giá

Trạng thái C(a,i) là số cách đổi số tiền a bằng mệnh giá từ i trở đi. Nhánh dùng một tờ vẫn giữ i để được dùng nhiều tờ cùng loại; nhánh bỏ tăng i nên không quay lại mệnh giá trước. Hai nhóm rời nhau, tránh đếm thứ tự đưa tiền.

```text
C(a,i):
    nếu a=0: trả 1
    nếu a<0 hoặc i hết mệnh giá: trả 0
    trả C(a−DENOMS[i],i) + C(a,i+1)
```

Cây với 50000đ (đơn vị nghìn đồng, phần dãy tờ 10 được rút gọn):

```text
C(50,500)
├── C(−450,500)=0
└── C(50,200)
    ├── C(−150,200)=0
    └── C(50,100)
        ├── C(−50,100)=0
        └── C(50,50)
            ├── C(0,50)=1                         [50]
            └── C(50,20)
                ├── C(30,20)
                │   ├── C(10,20)
                │   │   ├── C(−10,20)=0
                │   │   └── C(10,10)=1            [20,20,10]
                │   └── C(30,10)=1                [20,10,10,10]
                └── C(50,10)=1                    [10,10,10,10,10]
```

Nhãn thứ hai ở hình là mệnh giá đang xét, thay cho chỉ số i để dễ đọc. Mỗi C(x,10) với x dương là chuỗi dùng tờ 10 hoặc bỏ nó; ví dụ C(30,10) gọi C(20,10), rồi C(10,10), rồi C(0,10). Vì vậy C(10,10), C(20,10), C(30,10) bị tính lại ở nhiều nhánh. Cơ sở luôn trả về; mỗi nhánh giảm tiền hoặc giảm số mệnh giá còn lại nên dừng.

### Giải pháp 2: quy hoạch động một chiều

Chia tiền và mệnh giá cho 10000, đặt U=amount/10000 và d là số mệnh giá còn xét. dp[s] đếm số cách tạo tổng s bằng những mệnh giá đã đưa vào bảng; khởi tạo dp[0]=1, các ô khác 0.

```text
dp=[0]*(U+1); dp[0]=1
cho mỗi mệnh giá c trong DENOMS[i:] (đổi sang đơn vị 10000):
    cho s từ c tăng tới U:
        dp[s] += dp[s−c]
trả dp[U]
```

Đây là cách tính từ cơ sở lên, không có cây gọi đệ quy; các ô bảng thay cho các bài toán con ở cây GP1. Với 50000, các mệnh giá 50,20,10 đơn vị bị bỏ qua vì quá lớn; sau tờ 5 có 1 cách cho tổng 5, sau tờ 2 vẫn có 1, sau tờ 1 thành 4 cách. Vòng mệnh giá nằm ngoài bảo đảm mỗi tổ hợp chỉ được thêm một lần; vòng tổng tăng cho phép dùng một mệnh giá nhiều lần. Nếu đổi thứ tự hai vòng dễ đếm nhầm hoán vị.

## 4. Ít tờ nhất bằng đệ quy

fewest_notes lấy `count,remaining=divmod(amount,DENOMS[i])`, gọi tiếp với i+1, ghép cặp hiện tại nếu count>0. Cơ sở amount=0 hoặc đã hết mệnh giá trả []; i luôn tăng nên tối đa 7 frame với 6 loại tiền. Ví dụ 1780000 cho `[(500000,3),(200000,1),(50000,1),(20000,1),(10000,1)]`.

Với bộ mệnh giá 1,2,5,10,20,50 (đơn vị 10000), có thể thay các nhóm tờ nhỏ bằng tờ lớn mà không tăng số tờ: hai tờ 1→một tờ 2, hai tờ 2 và một tờ 1→một tờ 5, hai tờ 5→một tờ 10, và tương tự ở hàng chục. Khi chuẩn hóa như vậy ta thu được cách lấy nhiều tờ lớn nhất trước. Kết luận tối ưu ở đây gắn với bộ tiền của đề, không áp dụng cho mọi bộ mệnh giá bất kỳ.

## 5. So sánh, số đo và lựa chọn

| Tiêu chí | Giải pháp 1 | Giải pháp 2 |
|---|---|---|
| Tốc độ | Tính lặp các trạng thái; cận trên tổng quát O(2^(U+d)); khi d cố định có cận O((U+1)^d) | O(dU) phép cộng |
| Bộ nhớ phụ | O(U+d) stack | O(U) ô bảng |
| Độ sâu đệ quy | O(U+d), với U≤300,d≤6 không cần tăng giới hạn | Không đệ quy, stack O(1) |
| Độ dễ đọc | Công thức hai nhánh ngắn, cần hiểu chỉ số i | Cần hiểu thứ tự cập nhật dp để không đếm thứ tự tờ |
| Phù hợp bối cảnh | Dùng minh họa hoặc kiểm chứng số tiền nhỏ | Dùng cho quầy khi số tiền tới 3000000 |

Big-O đếm phép toán số nguyên; fewest_notes có thời gian O(d²) nếu tính cả sao chép list do phép nối trên từng mức, bộ nhớ đồng thời O(d); d=6 cố định nên rất nhỏ. Nếu chỉ đếm số bước chia/tách mệnh giá thì là O(d).

Máy đo: Python 3.12.10, Windows 10 build 19044, Intel Core i5-6300U @ 2.40 GHz. Đo ngày 06/12/2026 bằng `benchmark((500000,1000000,1500000))`, number=1. Hai giải pháp không giữ cache giữa các lượt; thời gian đo bằng timeit, ms/lần.

| Số tiền | GP1 (ms) | GP2 (ms) |
|---|---|---|
| 500000 | 4.344 | 0.0350 |
| 1000000 | 45.325 | 0.0648 |
| 1500000 | 288.950 | 0.0760 |

Chọn GP2 vì bảng có nhiều nhất 301 ô, chỉ 6 mệnh giá, không lặp cây đệ quy. Kiểm tra 3000000 trả 393119 cách trong 1 giây; cả bộ đạt 7/7 mục. Số đo một lượt chịu nhiễu tải máy, nhưng mức tăng chi phí của GP1 thể hiện rõ việc tính lại bài toán con.

# Phân tích và thiết kế: minigame Shopee

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| 1. Ghi lượt | Chuỗi mã nguyên 0–999999; bỏ khoảng trắng đầu cuối | `Đã ghi lượt của <mã 6 chữ số>. Tổng <n> lượt.` | Sai: `Lỗi: Mã người dùng phải là số từ 0 đến 999999`; không append |
| 2. Người chơi | Menu phụ chọn 1/2 | `<d> người chơi: ...`, in tối đa 10 mã đầu, mỗi mã đủ 6 chữ số | Menu phụ sai: `Lựa chọn không hợp lệ.`; dữ liệu rỗng trả [], số người là 0 |
| 3. Số lượt một người | Chuỗi mã như chức năng 1 | `<mã 6 chữ số> đã lắc <k> lượt.` | Mã không xuất hiện có 0 lượt; nhập sai cùng thông báo ở chức năng 1 |
| 4. Đo | n cố định 2000,4000,8000 | Bảng ms/lần của hai giải pháp | Dữ liệu đo riêng, không thay list lượt đang lưu |
| 5. Thoát | Chuỗi `5` | `Đã khóa minigame. Tạm biệt!` | Dừng vòng lặp |

Menu chính sai: `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.` Mã 0 và 999999 hợp lệ, 000003 được lưu thành số nguyên 3; chỉ khi in mới thêm số 0 đủ 6 chữ số. Một mã được ghi nhiều lượt. count_turns trả số lần xuất hiện, không phải số người phân biệt.

Hai hàm unique nhận list mã hợp lệ và trả list mới theo thứ tự xuất hiện đầu tiên, không làm đổi dữ liệu gốc. Nghiệp vụ không gọi input/print. Giữ nguyên make_turns, make_big_turns và show_menu có sẵn; không dùng dict hoặc set trong hai thuật toán.

## 2. Luồng chương trình

1. Khởi tạo bản sao 8 lượt mẫu; lặp menu, đọc lựa chọn dạng chuỗi.
2. Chọn 1: parse_user_id kiểm tra mã, add_turn append và trả mã để in. Chọn 2: đọc menu phụ, gọi unique_v1 hoặc unique_v2, in tổng số người và 10 mã đầu.
3. Chọn 3: dùng lại parse_user_id rồi count_turns, không thêm lượt mới khi tra cứu. Chọn 4: tạo dữ liệu ngoài đoạn đo, timeit đo mỗi giải pháp rồi đổi giây sang ms và chia number.
4. Chọn 5: in lời chào và thoát; menu sai thông báo rồi lặp. ValueError được bắt tại menu, thêm tiền tố `Lỗi: `; EOF/Ctrl+C kết thúc gọn.

## 3. Hai giải pháp

### Giải pháp 1

Duyệt lượt theo thời gian, giữ list result. Với mỗi mã, dò result bằng phép `in`; mã chưa có thì append, mã có thì bỏ qua. Không sắp xếp nên mã đầu tiên xuất hiện trước vẫn đứng trước.

```text
result=[]
cho user trong turns:
    nếu user không có trong result: append user
trả result
```

Trường hợp n lượt có n mã khác nhau, phải so sánh 0+1+...+(n−1)=n(n−1)/2 phần tử. Tổng thời gian O(nd), với d là số mã khác nhau; xấu nhất d=n là O(n²). Nếu toàn bộ cùng một mã thì gần tuyến tính. Bộ nhớ kết quả O(d), ngoài kết quả chỉ O(1) biến phụ.

### Giải pháp 2

Dựa vào mã nguyên trong miền hữu hạn 0..999999, tạo list seen có U=1000000 ô False. Với một lượt của user, đọc seen[user] trực tiếp; nếu False thì đổi True và append user. Mỗi lần xuất hiện đầu tiên được thêm đúng lúc duyệt nó, giữ đúng thứ tự. Không duyệt lại mảng cờ theo chỉ số để xuất kết quả, vì làm vậy sẽ sắp theo mã và sai yêu cầu.

```text
turns rỗng -> []
seen=[False]*1000000; result=[]
cho user trong turns:
    nếu seen[user] là False:
        seen[user]=True
        append user vào result
trả result
```

Minh họa chung trên 8 lượt mẫu; các list chỉ viết mã rút gọn theo giá trị nguyên, khi in mã 3 thành 000003:

| Lượt | Mã | Mã mới? | Result sau lượt |
|---|---|---|---|
| 1 | 100245 | Có | [100245] |
| 2 | 532001 | Có | [100245,532001] |
| 3 | 100245 | Không | Giữ nguyên |
| 4 | 777777 | Có | [100245,532001,777777] |
| 5 | 532001 | Không | Giữ nguyên |
| 6 | 100245 | Không | Giữ nguyên |
| 7 | 3 | Có | [100245,532001,777777,3] |
| 8 | 888120 | Có | [100245,532001,777777,3,888120] |

GP1 dò lần lượt 0,1,1,2,2,1,3,4 phần tử ở 8 lượt, tổng 14 phép so mã. GP2 chỉ cần một lần xem cờ mỗi lượt sau khi tạo cờ. Cả hai trả cùng list 5 người; lượt 1,3,6 của 100245 chỉ tạo một mục nhưng count_turns vẫn trả 3.

## 4. So sánh

| Tiêu chí | Giải pháp 1 | Giải pháp 2 |
|---|---|---|
| Tốc độ (Big-O, số đo) | O(nd), xấu nhất O(n²); n=8000: 257.381 ms | O(U+n), gồm khởi tạo cờ; n=8000: 4.452 ms |
| Bộ nhớ phụ (getsizeof) | O(d) gồm kết quả; không có bảng cờ; kết quả d=4001 là 33048 byte | O(U+d) gồm kết quả; cờ 8000056 byte, kết quả d=4001 là 33048 byte |
| Độ dễ đọc | Ít dòng, phép in quen thuộc | Cần hiểu chỉ số mã và cờ đã gặp |
| Dễ bảo trì | Ít phụ thuộc miền mã, nhưng dễ quên chi phí dò list | Phụ thuộc MAX_ID và dữ liệu đầu vào hợp lệ; đổi miền mã phải đổi kích thước cờ |
| Phù hợp đợt 12.12 | Chỉ phù hợp dữ liệu nhỏ | Phù hợp hàng trăm nghìn lượt khi chấp nhận bộ nhớ cho U ô |

Nếu không tính list kết quả mà chỉ xét vùng làm việc, GP1 là O(1), GP2 là O(U). Với U cố định, GP2 thường được gọi là O(n), nhưng phải tính chi phí khởi tạo U ô khi so thời gian cho lô nhỏ. Hàm có nhánh rỗng trả [] ngay nên không cấp phát cờ khi không có lượt.

Phiên bản Python, máy đo: Python 3.15.0, Windows 10 build 19044, Intel Core i5-6300U @ 2.40 GHz; ngày 08/12/2026. Chạy `benchmark((2000,4000,8000))`, number=1, timeit đo ms/lần; tạo lượt trước khi đo. GP2 tạo cờ mới ở mỗi lần gọi, số đo đã bao gồm khởi tạo cờ.

| n | Giải pháp 1 (ms) | Giải pháp 2 (ms) |
|---|---|---|
| 2.000 | 12.986 | 6.444 |
| 4.000 | 54.440 | 4.167 |
| 8.000 | 257.381 | 4.452 |

Đo bộ nhớ: `sys.getsizeof([False]*(MAX_ID+1))` là **8000056 byte**, khoảng 7.63 MiB. List lưu các tham chiếu tới False/True dùng chung, không phải một bit cho mỗi người và không tạo một triệu đối tượng bool riêng. getsizeof là kích thước nông của list, không cộng mọi đối tượng được trỏ tới. Kết quả list 4001 người từ 8000 lượt có kích thước 33048 byte; 150001 người từ 300000 lượt là 1283160 byte. Chưa tính list đầu vào và các số nguyên bên trong; list kết quả tham chiếu lại các mã đã có.

Lựa chọn và lý do: dùng GP2 cho đợt 12.12 vì chi phí O(U+n) thấp hơn dò lặp cả result khi n và d lớn. Với 300000 lượt, đo riêng 0.033560 giây, trả đúng 150001 người; bộ kiểm tra xác nhận trong 1 giây. Đổi lại cần khoảng 8 MB cho vùng cờ; nếu miền mã trở nên rất lớn, cách đánh dấu trực tiếp này cần được đánh giá lại.

Các số đo một lượt chịu tải máy/cấp phát bộ nhớ nên không bắt buộc tăng đều; GP2 ở 2000 lượt chậm hơn ở 4000 trong lần đo này không làm thay đổi Big-O. kiem_tra.py đạt 7/7 mục, gồm 200 bộ ngẫu nhiên, mã biên 0/999999, list rỗng, dữ liệu sai và chuỗi thao tác CLI.

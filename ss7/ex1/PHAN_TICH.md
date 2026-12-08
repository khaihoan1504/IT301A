# Phân tích và thiết kế: giá cổ phiếu SSI

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| 1. Thêm giá | Chuỗi giá nguyên 1000–10000000 đồng | `Đã thêm phiên <n>.`; append ở cuối, trả số phiên mới | Sai: `Lỗi: Giá phải là số nguyên từ 1.000 đến 10.000.000`; list giữ nguyên |
| 2. Gần nhất | k nguyên dương | Các giá theo thứ tự thời gian; `Trung bình <số phiên thực lấy> phiên: <giá>` | k>n lấy tất cả; list rỗng trả ([],None); k sai: `Lỗi: Số phiên phải là số nguyên dương` |
| 3. Mua bán quá khứ | List giá nguyên, phiên đánh số từ 1 | `Mua phiên <a>, bán phiên <b>: lãi <tiền> mỗi cổ phiếu.` | Rỗng, một phiên, giảm dần hoặc chỉ hòa vốn: `Không có cách mua bán nào có lãi.` |
| 4. Đo | n cố định 50000,100000,200000 | Bảng ms/lần và getsizeof list, tỉ lệ thời gian so dòng trước | Dữ liệu giả lập riêng, không đổi giá đang lưu |
| 5. Thoát | Chuỗi `5` | `Lưu ý: số liệu chỉ để học, không phải khuyến nghị đầu tư. Tạm biệt!` | Kết thúc vòng lặp |

Menu sai: `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.` Mã nghiệp vụ chỉ trả dữ liệu hoặc ValueError; input/print nằm trong main.py. Giữ nguyên các hàm make_prices, make_big_prices, money và show_menu có sẵn.

recent_average tạo lát cắt mới của tối đa k giá cuối, không đổi list gốc, trung bình là tổng // số phần tử thực lấy. Với mẫu, 3 giá cuối là [102800,101900,103500], trung bình 102733. best_trade trả tuple (phiên mua, phiên bán, lãi) hoặc None; bán phải sau mua, lãi phải dương. Hòa lãi chọn bán sớm nhất rồi mua sớm nhất: [5000,3000,3000,6000,6000] trả (2,4,3000).

## 2. Luồng chương trình

1. Lấy bản sao 10 giá mẫu, lặp in menu và đọc lựa chọn dạng chuỗi.
2. Chọn 1: đọc giá, kiểm tra hợp lệ rồi mới append; chọn 2: đọc k, lấy lát cắt/trung bình, in số phiên thực lấy; chọn 3: gọi best_trade và in tuple hoặc thông báo không lãi.
3. Chọn 4: tạo list giả lập ngoài thời gian bấm giờ, timeit đo best_trade, lấy getsizeof và in tỉ lệ từ dòng thứ hai.
4. Chọn 5: in lời chào, break; lựa chọn khác: thông báo rồi lặp. ValueError được bắt và thêm tiền tố `Lỗi: `; EOF/Ctrl+C kết thúc gọn.

## 3. Thử mọi cặp và một lượt duyệt

| Cách | Số phép so sánh | Big-O | Ước tính 500.000 phiên |
|---|---|---|---|
| Thử mọi cặp mua trước bán | n(n−1)/2 cặp cần xét | Θ(n²) thời gian, O(1) bộ nhớ phụ | 124999750000 cặp; ngoại suy khoảng 14842 giây, tương đương 4,12 giờ |
| Một lượt | n−1 phiên bán, mỗi phiên 2 so sánh chính (lãi, giá thấp nhất): 2(n−1) | Θ(n) thời gian, O(1) bộ nhớ phụ | 499999 lượt, 999998 so sánh chính; đo thực tế 0.047853 giây |

Ước tính bản thử cặp dựa trên cùng máy, chạy hàm hai vòng lặp trên 2000 phiên mất 0.237356 giây cho 1999000 cặp, nhân tỉ lệ số cặp. Đây là ngoại suy theo số phép xét, không phải thời gian đã chạy đủ 500000 phiên; tải máy/cache có thể làm kết quả khác. Không cần chờ chạy bản bậc hai trên dữ liệu lớn.

Thiết kế một lượt: giữ lowest_price và lowest_index của các phiên trước phiên bán hiện tại. Tính profit trước khi cập nhật giá thấp nhất, nên không mua và bán cùng phiên. Nếu profit>best_profit thì thay giao dịch tốt nhất; nếu bằng thì giữ giao dịch đã tìm trước, tức bán sớm hơn. Chỉ thay lowest_index khi gặp giá thấp hơn nghiêm ngặt, nên giá thấp nhất lặp lại vẫn giữ phiên mua sớm nhất.

```text
n<2 -> None
lowest_price=prices[0]; lowest_index=0; best_profit=0; best=None
cho sell từ 1 tới n−1:
    profit=prices[sell]−lowest_price
    nếu profit>best_profit: lưu (lowest_index+1,sell+1,profit)
    nếu prices[sell]<lowest_price: cập nhật lowest_price, lowest_index
trả best
```

Bất biến: trước vòng sell, lowest_price là giá nhỏ nhất thuộc đúng các phiên 0..sell−1 và chỉ số là lần đầu đạt giá đó; best là giao dịch tốt nhất với các phiên bán đã xét, theo đúng quy tắc hòa. Mỗi phiên chỉ cần xét bán với giá mua thấp nhất trước nó; không cần thử lại từng phiên mua. Không cắt hoặc sao chép list trong best_trade.

Chạy tay trên 10 phiên mẫu:

| Phiên | Giá | Phiên thấp nhất đến đây | Lãi tốt nhất |
|---|---|---|---|
| 1 | 97500 | 1 | 0, chưa có giao dịch |
| 2 | 98200 | 1 | 700: mua 1, bán 2 |
| 3 | 96800 | 3 | 700: mua 1, bán 2 |
| 4 | 95400 | 4 | 700: mua 1, bán 2 |
| 5 | 99100 | 4 | 3700: mua 4, bán 5 |
| 6 | 101300 | 4 | 5900: mua 4, bán 6 |
| 7 | 100200 | 4 | 5900: mua 4, bán 6 |
| 8 | 102800 | 4 | 7400: mua 4, bán 8 |
| 9 | 101900 | 4 | 7400: mua 4, bán 8 |
| 10 | 103500 | 4 | 8100: mua 4, bán 10 |

Cột phiên thấp nhất tính sau khi xử lý phiên của dòng đó; việc tính lãi trong vòng vẫn dùng giá thấp nhất của những phiên trước, rồi mới cập nhật cực tiểu.

## 4. Số đo trên máy của bạn

Phiên bản Python, máy đo: Python 3.15.0, Windows 10 build 19044, Intel Core i5-6300U @ 2.40 GHz; ngày 08/12/2026. Dùng `benchmark((50000,100000,200000))`, mặc định number=5; thời gian timeit tổng 5 lượt chia 5 rồi đổi ra ms/lần. Tạo dữ liệu ngoài đoạn đo.

| n | best_trade (ms) | getsizeof (byte) |
|---|---|---|
| 50.000 | 3.83264 | 444376 |
| 100.000 | 11.29318 (x2.95) | 800984 (x1.80) |
| 200.000 | 23.42164 (x2.07) | 1624056 (x2.03) |

Thời gian và kích thước list có xu hướng tăng theo n; tỉ lệ không bắt buộc chính xác 2 vì tải máy, bộ cấp phát và dung lượng dự phòng của list. sys.getsizeof(prices) chỉ tính bản thân đối tượng list và vùng tham chiếu của nó, **không cộng bộ nhớ các số nguyên được tham chiếu**. Đây không phải tổng bộ nhớ sâu của toàn bộ dữ liệu; không được diễn giải cột byte là tổng RAM của các giá trị.

Độ phức tạp các thao tác còn lại: add_price append trung bình O(1), khi đổi vùng có thể O(n); recent_average với q=min(k,n) cần O(q) thời gian và O(q) bộ nhớ cho lát cắt; best_trade O(n) thời gian, O(1) biến phụ. Chuỗi lỗi giá không làm đổi list, benchmark không đổi list đang dùng.

Kiểm chứng bằng Python 3.15: kiem_tra.py đạt 7/7 mục, gồm 300 dãy ngẫu nhiên so với thử mọi cặp, quy tắc hòa, 500000 phiên trong 1 giây, thêm giá sai và menu CLI. Dữ liệu mẫu trả (4,10,8100); giá giảm dần, rỗng hoặc một phiên đều None.

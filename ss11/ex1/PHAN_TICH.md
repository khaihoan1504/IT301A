# Phân tích và thiết kế: màn hình bếp Jollibee

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| 1. Xem màn hình | Board hiện tại, orders là deque(maxlen=6) | Mỗi dòng `<mã> \| <món>`, cuối `Đang hiện <k>/6 đơn` | Chỉ hiện đơn còn trên màn hình, rỗng có 0/6; không thay đổi dữ liệu |
| 2. Thêm đơn | Chuỗi tên món; strip hai đầu, dài 1–40 ký tự | `Đã thêm <mã>: <món>.`; add_order trả (đơn mới, đơn rời màn hình hoặc None) | Khi đủ 6 đơn, in thêm `<mã cũ nhất> rời màn hình.`; tên sai: `Lỗi: Tên món phải có từ 1 đến 40 ký tự` |
| 3. Làm xong | Chuỗi mã, strip và upper | `Đã xong <mã>: <món>.`; finish trả tuple vừa bỏ | Không còn trên màn hình: `Lỗi: Đơn <mã> không có trên màn hình`; không đổi dữ liệu |
| 4. Đo | N=1000,2000,4000; m=20000 lần thêm | Bảng ms/lượt của del đầu list, cắt lát, deque(maxlen) | Dùng cùng N,m, mỗi hàm tạo dữ liệu riêng |
| 5. Thoát | Chuỗi `5` | `Bếp đóng ca. Tạm biệt!` | Kết thúc vòng lặp |

Menu sai: `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.` Các hàm nghiệp vụ trả dữ liệu hoặc ValueError, không input/print. Board, make_board, keep_last_del, keep_last_slice và show_menu có sẵn được giữ nguyên.

Đơn là tuple (mã, món), thứ tự trong deque từ cũ nhất bên trái tới mới nhất bên phải. issued đếm số mã đã cấp, không phải số đơn đang hiện; chỉ tăng sau khi tên hợp lệ, không giảm khi một đơn hoàn thành hoặc rời màn hình. Vì vậy lỗi nhập không tiêu hao mã và làm xong JB004 không khiến mã mới bị dùng lại.

## 2. Luồng chương trình

1. make_board tạo 5 đơn mẫu, issued=5; lặp in menu và đọc lựa chọn dạng chuỗi.
2. Thêm đơn: strip tên và kiểm tra độ dài trước mọi thay đổi. Nếu đang có 6 đơn, giữ tham chiếu đơn ở đầu để trả về; tăng issued, tạo tuple rồi append. deque tự loại đúng đơn cũ nhất khi đầy, không popleft thủ công.
3. Bếp hoàn thành: chuẩn hóa mã, duyệt tìm tuple đúng mã, gọi orders.remove(tuple) rồi return ngay; không tìm thấy thì ValueError. Thêm đơn sau đó chỉ đẩy đơn cũ ra nếu deque lại thật sự đầy.
4. Xem: duyệt các đơn và in số lượng; đo: gọi bench_window trên dữ liệu riêng; thoát: in lời chào và break. ValueError được bắt tại menu, thêm `Lỗi: ` và tiếp tục. EOF/Ctrl+C kết thúc gọn.

Chạy tay trạng thái chính: [JB001..JB005] thêm JB006 thành 6 đơn, chưa có đơn rời. Thêm JB007 khi đủ 6 thì JB001 rời, còn JB002..JB007. Làm xong JB004 còn 5 đơn; lần thêm Nước cam nhận JB008 và không đẩy thêm đơn nào ra, cuối cùng còn JB002,JB003,JB005,JB006,JB007,JB008. JB001 đã rời màn hình nên finish(JB001) phải báo không có, không tự xem đó là một lần hoàn thành hợp lệ.

## 3. Ba cách giữ N phần tử gần nhất

| Cách | Mỗi lần thêm (Big-O theo N) | m lần thêm |
|---|---|---|
| del items[0] | Khi chưa đầy: append khấu hao O(1); khi đầy: O(N) do dời N−1 tham chiếu | O(m + max(m−N,0)·N); với m lớn hơn N nhiều thì O(mN) |
| cắt lát | Sao chép min(k,N) phần tử ở lần thêm thứ k, tối đa O(N) | O(tổng min(k,N), k=1..m), thường O(mN) khi m≥N |
| deque(maxlen) | O(1) theo N ở hai đầu; tự bỏ phần tử cũ khi đầy | O(m), không tăng tuyến tính theo kích thước cửa sổ |

Phân tích dùng N≥1, m≥0 như dữ liệu trong bài. Nếu m<N, cách del không phải xóa đầu nên chỉ O(m), trong khi cắt lát vẫn sao chép các list dài 1,2,...,m nên O(m²). Với m≥N, tổng phần tử sao chép bởi cắt lát là N(N+1)/2+(m−N)N. Cả ba giữ tối đa min(m,N) phần tử; cắt lát còn tạo list tạm và các tham chiếu được sao chép ở mỗi bước.

keep_last_deque tạo deque(maxlen=N), append lần lượt 0..m−1 và trả deque. Không dùng del hoặc popleft để tự giới hạn số lượng. Khi m<N vẫn giữ đầy đủ các phần tử đã thêm, theo đúng thứ tự; ví dụ N=5,m=2 trả deque([0,1],maxlen=5).

Phiên bản Python, máy đo: Python 3.15.0, Windows 10 build 19044, Intel Core i5-6300U @ 2.40 GHz; ngày 14/12/2026. Chạy `bench_window((1000,2000,4000))`, m=20000. Mỗi hàm được đo 3 lượt riêng bằng timeit.repeat(repeat=3,number=1), lấy nhỏ nhất rồi đổi giây sang ms. Mỗi lượt bao gồm dựng cửa sổ rỗng và thêm đủ m số; không dùng dữ liệu nghiệp vụ đang hiển thị.

| N | del items[0] (ms) | cắt lát (ms) | deque (ms) |
|---|---|---|---|
| 1.000 | 22.9002 | 73.3694 | 0.7891 |
| 2.000 | 51.4761 (x2.25) | 185.7604 (x2.53) | 1.0931 (x1.39) |
| 4.000 | 89.3560 (x1.74) | 303.0137 (x1.63) | 1.1216 (x1.03) |

Khi N gấp đôi với m cố định, hai cách list có xu hướng chậm hơn vì mỗi lần dời/sao chép nhiều tham chiếu hơn. Deque gần như không đổi theo N vì số lần append vẫn là m. Tỉ lệ thực tế không bắt buộc chính xác 2 hoặc 1: còn có pha ban đầu chưa đầy, cấp phát và nhiễu tải máy; số đo là kết quả trên máy này, không chép số của đề.

## 4. finish và kết luận

finish dò tìm mã O(N), rồi deque.remove(tuple) cũng có chi phí O(N) xấu nhất; tổng vẫn O(N), không phải O(N²). Hàm return ngay sau khi remove nên không tiếp tục iterator trên deque vừa bị thay đổi. Với màn hình tối đa 6 đơn, số phần tử cần xét/dời rất nhỏ nên cách đơn giản này phù hợp.

Nếu cửa sổ có 100000 phần tử, việc tìm và xóa một đơn bất kỳ có thể phải xử lý lượng phần tử theo N ở mỗi lần gọi. Khi cần hoàn thành/xóa giữa thường xuyên ở quy mô đó, không được suy ra mọi thao tác deque đều O(1); cần đánh giá cấu trúc có chỉ mục và hỗ trợ gỡ phần tử theo mã. deque(maxlen) vẫn phù hợp tác vụ chỉ giữ/thêm sự kiện gần nhất ở hai đầu, nhưng không tự giải quyết tìm/xóa giữa.

Chọn deque(maxlen=6) cho màn hình bếp và deque(maxlen=N) cho cửa sổ sự kiện của báo cáo. issued độc lập số lượng đang hiện bảo đảm mã tăng liên tục. Bộ kiểm tra gốc đạt **5/5 mục**, gồm đơn rời màn hình đúng lúc, làm xong rồi thêm khi còn chỗ, tên/mã sai, ít hơn N, số đo và thao tác CLI.

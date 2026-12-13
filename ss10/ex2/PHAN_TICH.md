# Phản biện mã do AI viết: hàng đợi bằng hai ngăn xếp

## 1. Các bộ dữ liệu thử

Ký hiệu: E(A)=enqueue(A), D=dequeue(), P=peek(), S=size(); các đầu ra được liệt kê theo thứ tự thao tác không phải enqueue. Với rỗng, `lỗi` trong bảng là đúng IndexError("hàng đợi rỗng"). Kỳ vọng được xác định trước khi chạy mã AI gốc; mã gốc đã được lưu riêng trước khi sửa.

| Bộ | Chuỗi thao tác | Kết quả đúng | Kết quả của mã AI | Đúng / Sai | Sau khi sửa (TwoStackQueue / DequeQueue) |
|---|---|---|---|---|---|
| 1 | E(A),E(B),D,E(C),D | A,B | A,C | Sai FIFO | A,B / A,B |
| 2 | E(A),P | A | lỗi | Sai peek khi phiếu chỉ ở _in | A / A |
| 3 | E(A),E(B),E(C),D,S | A,2 | A,0 | Sai size khi phiếu ở _out | A,2 / A,2 |
| 4 | D trên hàng rỗng | lỗi | lỗi | Đúng | lỗi / lỗi |
| 5 | P trên hàng rỗng | lỗi | lỗi | Đúng | lỗi / lỗi |
| 6 | E(A),E(B),D,D,E(C),P,S,D,S | A,B,C,1,C,0 | A,B,lỗi,1,C,0 | Sai peek sau khi rỗng rồi thêm lại | Khớp toàn bộ kỳ vọng / Khớp toàn bộ kỳ vọng |
| 7 | E(A),E(B),D,P,E(C),P,S,D,D | A,B,B,2,B,C | A,B,B,1,C,B | Sai size và FIFO khi cả hai stack có phiếu | Khớp toàn bộ kỳ vọng / Khớp toàn bộ kỳ vọng |
| 8 | E(A),E(A),D,P,D | A,A,A | A,A,A | Đúng với phiếu cùng giá trị | A,A,A / A,A,A |

Ca 1,2,3 đã làm lộ cả ba lỗi khác nhau; các ca còn lại tránh kết luận sai rằng mọi dữ liệu đều lỗi. Sau sửa, cả 8 ca đều chạy trên TwoStackQueue lẫn DequeQueue và đúng. peek có thể dồn lại vùng lưu nội bộ nhưng không lấy mất phiếu và không làm thay đổi thứ tự/số lượng của hàng đợi.

### Đối chứng 2000 thao tác ngẫu nhiên

Dùng random.Random(10), mỗi bước chọn một trong enqueue/dequeue/peek/size; enqueue ở bước chỉ số 0-based k ghi mã TH{k:04d}. Mã đối chứng là list dùng append/pop(0), peek ở chỉ số 0, size là len; thao tác trên rỗng chuẩn hóa thành cùng lỗi. Chạy tiếp đủ 2000 thao tác để ghi số lần kết quả khác nhau, không dừng ở lỗi đầu.

Sai khác đầu tiên của bản AI là **thao tác thứ 6**:

| Bước | Thao tác | Kết quả đúng | Mã AI |
|---|---|---|---|
| 1 | E(TH0000) | Thêm phiếu | Thêm phiếu |
| 2 | S | 1 | 1 |
| 3 | S | 1 | 1 |
| 4 | E(TH0003) | Thêm phiếu | Thêm phiếu |
| 5 | D | TH0000 | TH0000 |
| 6 | S | 1 | 0, vì _in=[], _out=[TH0003] |

Trong cả lượt cũ có 1413 kết quả khác đối chứng; đây là tổng sai khác khi tiếp tục chạy sau các lỗi, không phải 1413 lỗi thuật toán độc lập. Sau sửa, cả hai lớp khớp đủ 2000 thao tác và lấy nốt phần còn lại đúng thứ tự, không có sai khác. Dữ liệu và seed được giữ trong test_tra_hang_bo_sung.py để chạy lại.

## 2. Các lỗi tìm được

| Lỗi | Bộ dữ liệu làm lộ lỗi | Dòng lệnh gây lỗi | Nguyên nhân |
|---|---|---|---|
| 1. Chồng phiếu mới lên phiếu cũ | Bộ 1,7 | `while self._in: self._out.append(self._in.pop())` chạy vô điều kiện trong dequeue | _out đang có phiếu cũ, đổ phiếu mới vào làm phiếu mới nằm trên đỉnh và bị lấy trước |
| 2. peek báo rỗng sai | Bộ 2,6 | `if not self._out: raise IndexError(...)` trong peek | Chưa kiểm tra/chuyển phiếu đang có ở _in sang _out |
| 3. size bỏ sót | Bộ 3,7 và bước ngẫu nhiên 6 | `return len(self._in)` | Phiếu đang ở _out cũng vẫn thuộc hàng đợi |

### Chạy tay lỗi 1

| Thao tác | _in | _out | Trả về |
|---|---|---|---|
| Ban đầu | [] | [] | — |
| E(A) | [A] | [] | — |
| E(B) | [A,B] | [] | — |
| D | [] | [B] | A |
| E(C) | [C] | [B] | — |
| D theo AI: đổ tiếp C rồi pop | [] | [B] | C, sai vì B cũ hơn |

Các stack được viết đáy bên trái, đỉnh bên phải. Chuỗi tối thiểu làm lộ FIFO cần một phiếu cũ còn trong _out và một phiếu mới ở _in: 2 lần thêm, 1 lần lấy, 1 lần thêm, 1 lần lấy. Sau sửa, ở dòng cuối _out có B nên không đổ C; trả B, giữ _in=[C], _out=[]. Lần D sau mới chuyển và trả C.

### Chạy tay lỗi 2

Chuỗi tối thiểu E(A),P:

| Thao tác | _in | _out | Trả về |
|---|---|---|---|
| Ban đầu | [] | [] | — |
| E(A) | [A] | [] | — |
| P theo AI | [A] | [] | IndexError, sai vì còn A |
| P theo bản sửa trên cùng trạng thái | [] | [A] | A, không pop và size vẫn 1 |

peek và dequeue cùng gọi _prepare_out để chuẩn bị phiếu đầu. Helper chỉ chuyển khi _out rỗng; nếu cả hai rỗng, lỗi vẫn đúng đặc tả.

### Chạy tay lỗi 3

Chuỗi tối thiểu E(A),E(B),D,S:

| Thao tác | _in | _out | Trả về |
|---|---|---|---|
| E(A) | [A] | [] | — |
| E(B) | [A,B] | [] | — |
| D | [] | [B] | A |
| S theo AI | [] | [B] | 0, sai vì còn B |
| S theo bản sửa | [] | [B] | len(_in)+len(_out)=1 |

Chỉ thêm một phiếu rồi lấy hết không làm lộ lỗi size vì cả hai stack đều rỗng và 0 tình cờ đúng.

## 3. Chi phí khấu hao

Điều kiện cho FIFO: **chỉ chuyển _in sang _out khi _out rỗng**. Khi _out còn phiếu, đó là các phiếu cũ hơn mọi phiếu ở _in và phải được lấy trước. Bất biến thứ tự chờ là các phiếu _out từ đỉnh xuống đáy, rồi tới các phiếu _in từ đáy lên đỉnh.

Điều kiện cho cách đếm chi phí mỗi phiếu: phiếu chỉ đi _in→_out một chiều, không bị chuyển ngược rồi chuyển lại; mỗi phiếu có tối đa một append vào _in, một pop khỏi _in, một append vào _out và một pop khỏi _out, tức tối đa 4 thao tác stack trong vòng đời. Nói "chép" ở đây là chuyển tham chiếu, không tạo bản sao giá trị phiếu.

Lưu ý phản biện: ngay mã AI ban đầu cũng chỉ chuyển mỗi phiếu từ _in sang _out một lần; lập luận khấu hao không đủ chứng minh FIFO. Phần sai của lời giải thích là "thứ tự luôn đúng" khi đổ chồng lên _out còn phiếu. Điều kiện _out rỗng bảo đảm đúng thứ tự; điều kiện không chuyển ngược bảo đảm không phát sinh chuyển lặp.

Sau sửa: enqueue, dequeue, peek có chi phí **khấu hao O(1)**; size O(1) cả xấu nhất. Một dequeue hoặc peek có thể **O(n) xấu nhất** nếu phải chuyển n phiếu. enqueue cũng có thể O(n) khi list nội bộ đổi vùng, nhưng append cuối list khấu hao O(1). Với E lần enqueue và số lần thao tác còn lại hữu hạn, tổng lần chuyển không quá E; do đó cả chuỗi thao tác có chi phí tuyến tính theo tổng số thao tác.

Có thể dùng thế năng 2·len(_in): enqueue thêm một phiếu tích trữ 2 đơn vị; chuyển k phiếu tốn 2k thao tác stack nhưng giảm thế năng 2k. Đây là khấu hao theo mô hình thao tác stack; chi phí cấp phát của list vẫn được tính khấu hao theo cơ chế mảng động.

## 4. Nhật ký giữ – sửa – loại bỏ

| Phần trong mã của AI | Quyết định (giữ / sửa / loại bỏ) | Lý do |
|---|---|---|
| Hai ngăn xếp _in, _out | Giữ | Cấu trúc đáp ứng hệ thống chỉ có stack; một phía nhận mới, một phía phục vụ phiếu cũ |
| Vòng đổ trong dequeue | Sửa | Đưa vào _prepare_out dùng chung và chỉ đổ khi _out rỗng |
| peek đọc thẳng _out | Sửa | Gọi _prepare_out trước, kiểm tra rỗng rồi đọc đỉnh, không pop |
| size chỉ đếm _in | Loại bỏ, thay bằng tổng hai độ dài | Cần tính cả phiếu đang nằm ở _out |
| Lời giải thích "thứ tự luôn đúng" | Loại bỏ và thay bằng bất biến FIFO | Bản cũ sai với thêm/lấy xen kẽ; độ phức tạp đúng chưa chứng minh thứ tự đúng |

## 5. Giải pháp thứ hai

Ý tưởng: DequeQueue dùng collections.deque, enqueue append vào phải, dequeue popleft ở trái, peek đọc phần tử đầu và size lấy len. Trước khi dequeue/peek kiểm tra deque rỗng và chủ động báo cùng IndexError("hàng đợi rỗng") thay vì để thông báo mặc định khác đặc tả. Hai lớp có cùng giao diện khởi tạo, enqueue, dequeue, peek và size; không thêm ràng buộc về tính duy nhất của phiếu.

Đo thực tế ngày 14/12/2026: Python 3.15.0, Windows 10 build 19044, Intel Core i5-6300U @ 2.40 GHz. Dữ liệu 200000 phiếu số nguyên được tạo trước khi bấm giờ; mỗi lượt tạo queue mới, enqueue toàn bộ, peek một lần rồi dequeue hết, kiểm tra tổng và size cuối. Dùng timeit.repeat(repeat=5,number=1), lấy lượt nhanh nhất để giảm ảnh hưởng nhiễu; thời gian đã tính cả gọi phương thức và khởi tạo queue, không tính tạo tuple dữ liệu.

| Lớp | Thời gian nhỏ nhất (giây) | Khoảng 5 lượt (giây) |
|---|---|---|
| TwoStackQueue | 0.111505 | 0.111505–0.141292 |
| DequeQueue | 0.061555 | 0.061555–0.101964 |

| Tiêu chí | TwoStackQueue (đã sửa) | DequeQueue |
|---|---|---|
| Thời gian (xấu nhất / khấu hao) | dequeue/peek xấu nhất O(n), khấu hao O(1); enqueue khấu hao O(1), khi resize có thể O(n); size O(1) | append/popleft/đọc đầu/len đều O(1) theo mô hình thao tác hai đầu deque, không có lượt chuyển n phiếu |
| Bộ nhớ phụ | O(n) lưu tham chiếu trong hai stack; O(1) biến làm việc | O(n) vùng lưu deque; O(1) biến làm việc |
| Thời gian đo | 0.111505 giây cho lượt 200000 enqueue, 1 peek, 200000 dequeue | 0.061555 giây cùng lượt thao tác |
| Dễ đọc | Phải giữ đúng điều kiện chuyển và tính size của cả hai phía | Gần trực tiếp với giao diện hàng đợi, ít logic trạng thái hơn |
| Phù hợp với hệ thống kho | Phù hợp khi nền tảng chỉ có stack, chấp nhận độ trễ một lần chuyển | Phù hợp khi dùng được deque và muốn tránh đợt chuyển cả lô khi lấy đầu |

Giải pháp chọn và lý do: nếu nền tảng cho phép deque, chọn DequeQueue vì ngắn, ít điểm cần giữ bất biến và nhanh hơn trên lượt đo này. Nếu phải giữ ràng buộc hệ thống cũ chỉ có stack, dùng TwoStackQueue đã sửa; nó vẫn đúng FIFO và O(1) khấu hao, nhưng không bảo đảm mỗi dequeue luôn chạy hằng số. Không dùng chênh lệch của một phép thử để cam kết tốc độ trên mọi tải.

Kiểm chứng sau sửa: 3 test AI gốc vẫn xanh; 16 test chạy 8 bộ phản biện trên hai lớp và 2 test đối chứng 2000 thao tác đều đạt. Toàn ss10 đạt **37 passed**: ex1 gồm 8 test gốc + 8 bổ sung, ex2 gồm 3 test gốc + 18 bổ sung. Hai file test gốc và các README giữ nguyên. Đoạn chạy thử tra_hang.py khớp đúng 3 dòng README.

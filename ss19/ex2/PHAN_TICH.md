# Phản biện mã do AI viết về xếp hạng chuyến

## 1. Bộ dữ liệu thử

| STT | Dữ liệu | Kết quả đúng (dự đoán trước) | Kết quả mã AI | Lỗi nào lộ ra | Sau khi sửa |
|---|---|---|---|---|---|
| 1 | `FT110(275; 4.6), FT108(290; 4.9)` | `FT108, FT110` | `FT110, FT108` | Giá rẻ lấn tiêu chí điểm | Cả hai hàm trả `FT108, FT110` |
| 2 | Đảo thứ tự bộ 1 thành `FT108, FT110` | `FT108, FT110` | `FT108, FT110` | Bộ đối chứng, chiều đầu vào che lỗi so sánh | Cả hai hàm trả `FT108, FT110` |
| 3 | `A(300; 4.7), B(250; 4.7), C(275; 4.7)` | `B, C, A` | `B, C, A` | Bộ đối chứng cho tiêu chí giá khi điểm bằng nhau | Cả hai hàm trả `B, C, A` |
| 4 | `A, B, C` đều 250 nghìn, 4.7 điểm, mở bán theo thứ tự này | `A, B, C` | `C, B, A` | Trộn mất ổn định | Cả hai hàm trả `A, B, C` |
| 5 | `FT200(10:00), FT100(06:00)` đều 250 nghìn, 4.7 điểm, mở bán FT200 trước | `FT200, FT100` | `FT100, FT200` | Cùng khóa phải giữ thứ tự vào, kể cả khi giờ và mã có thứ tự khác | Cả hai hàm trả `FT200, FT100` |
| 6 | Ba chuyến cuối tệp `FT110(275; 4.6), FT108(290; 4.9), FT102(310; 4.8)` | `FT108, FT102, FT110` | `FT110, FT108, FT102` | So sánh sai ưu tiên điểm | Cả hai hàm trả `FT108, FT102, FT110` |
| 7 | List một chuyến FT101, thêm NEW vào kết quả trả về | Nguồn vẫn chỉ có FT101, kết quả là list riêng | Nguồn thành `FT101, NEW`, kết quả cùng đối tượng với nguồn | Nhánh cơ sở trả lại đầu vào | Cả hai hàm giữ nguồn chỉ có FT101 |
| 8 | List rỗng, thêm NEW vào kết quả trả về | Nguồn vẫn rỗng, kết quả là list riêng | Nguồn thành `[NEW]`, kết quả cùng đối tượng với nguồn | Nhánh cơ sở trả lại đầu vào | Cả hai hàm giữ nguồn rỗng |

Ký hiệu trong các ô gồm mã, giá tính bằng nghìn và điểm đánh giá. Giờ ở bộ 1, 2, 6 lần lượt là FT110 lúc 10:00, FT108 lúc 06:30 và FT102 lúc 07:00. Giờ của A, B, C lần lượt là 08:00, 09:00, 10:00. FT101 của bộ 7 là `("FT101", "05:30", 250, 4.8)`.

Các kết quả đúng được tính theo đặc tả trước khi chạy mã ban đầu. Sau khi sửa, các bộ 1 đến 6 được chạy trên cả hai hàm và kiểm tra luôn việc giữ nguyên nguồn. Bộ 7 và 8 được kiểm tra bằng cả so sánh đối tượng và thao tác thêm vào list kết quả.

## 2. Phân tích từng lỗi

### Lỗi 1

Lệnh `return a[3] > b[3] or a[2] < b[2]` cho phép giá thấp quyết định thứ tự ngay cả khi điểm khác nhau. Với chuyến L là 4.6 điểm, giá 275 và H là 4.9 điểm, giá 290, cả `comes_first(L, H)` và `comes_first(H, L)` của mã cũ đều là `True`. Hai tiêu chí đã bị ghép sai thứ tự ưu tiên.

| Bước trên đầu vào `[L, H]` | Xử lý của mã cũ | Kết quả |
|---|---|---|
| Chia | Trái `[L]`, phải `[H]` | Hai nửa chỉ có một phần tử |
| So sánh | `4.6 > 4.9` sai, nhưng `275 < 290` đúng | Chọn L |
| Ghép phần dư | Thêm H | `[L, H]`, sai thứ tự điểm |

Sửa thành `a[3] > b[3] or (a[3] == b[3] and a[2] < b[2])`. Chỉ khi điểm bằng nhau mới xét giá. Hàm so sánh giữ nghĩa chặt, nên hai chuyến cùng khóa đều cho kết quả `False` khi so theo cả hai chiều.

### Lỗi 2

Trong bước trộn cũ, khi `comes_first(left[i], right[j])` sai thì luôn lấy bên phải. Khi điểm và giá bằng nhau, phép so sánh chặt trả `False`, khiến bản ghi bên phải vượt lên trước bản ghi bên trái. Tính ổn định phụ thuộc vào cách xử lý hòa ở bước trộn.

| Bước trên đầu vào `[A, B]` cùng điểm và giá | Xử lý của mã cũ | Kết quả |
|---|---|---|
| Chia | Trái `[A]`, phải `[B]` | A mở bán trước B |
| So sánh | Cả điểm lớn hơn và giá thấp hơn đều sai | Rơi vào nhánh chọn phải, lấy B |
| Ghép phần dư | Thêm A | `[B, A]`, đảo thứ tự mở bán |

Sửa bước trộn bằng cách chỉ lấy bên phải khi `comes_first(right[j], left[i])` đúng. Trường hợp còn lại lấy bên trái, bao gồm cả khi hòa khóa. Các phần tử trong nửa trái vốn đứng trước nửa phải trong list vào nên cách này giữ tính ổn định qua mọi mức đệ quy.

### Lỗi 3

Ở nhánh `if len(trips) <= 1`, lệnh `return trips` trả chính list đầu vào. Các nhánh lớn hơn có list kết quả mới, nhưng list rỗng và list một chuyến bị dùng chung với kết quả.

| Bước trên đầu vào rỗng | Mã cũ | Đặc tả cần có |
|---|---|---|
| Gọi hàm | Độ dài 0 nên trả `trips` | Trả list mới có nội dung rỗng |
| Kiểm tra đối tượng | `result is trips` là `True` | Phải là `False` |
| `result.append(NEW)` | Nguồn cũng chứa NEW | Nguồn vẫn rỗng |

Sửa thành `return list(trips)`. Các bản ghi là tuple nên chép list ngoài là đủ cho yêu cầu sắp xếp và thao tác thêm, xóa phần tử trên kết quả.
## 3. Đánh giá lời giải thích của AI

| Nhận định | Đánh giá |
|---|---|
| Hàm `comes_first` gói hai tiêu chí trong một dòng nên gọn | Dòng viết ngắn nhưng sai quy tắc nghiệp vụ. Cần ràng buộc điểm bằng nhau trước khi xét giá |
| Merge sort luôn ổn định nên tự giữ thứ tự mở bán | Sai với cách trộn đã cho. Khi hai khóa bằng nhau, việc ưu tiên bên phải làm mất ổn định |
| Mọi nhánh đều tạo list mới | Sai ở nhánh độ dài 0 hoặc 1 |
| Ba test đã bao phủ mọi trường hợp | Sai. Các test thiếu trường hợp điểm cao nhưng đắt hơn ở chiều đầu vào làm lộ lỗi, khóa bằng nhau và kiểm tra đối tượng trả về |

Test đầu đã được xếp theo điểm với chuyến điểm cao nằm thuận chiều trong bước trộn, nên cách so sánh sai vẫn cho kết quả đúng. Test thứ hai dùng chuyến điểm cao đồng thời rẻ hơn, làm hai tiêu chí cùng dẫn đến một lựa chọn. Test thứ ba chỉ so nội dung bằng `==`, nên list dùng chung vẫn đạt.

Để kiểm chứng thêm, dùng `random.Random(20)` tạo 1.000 list có độ dài từ 0 đến 20. Giá chọn từ `(200, 225, 250, 275, 300, 350)`, điểm từ `(4.5, 4.6, 4.7, 4.8, 4.9)`. Mỗi mã có chỉ số riêng để nhận ra việc đảo các chuyến cùng khóa. Kết quả mong đợi được tạo bằng Insertion sort ổn định, chèn sau các phần tử bằng khóa.

Mã ban đầu khác kết quả mong đợi ở **769/1.000 list**. Sau khi sửa, Merge sort và giải pháp thứ hai đều khác **0/1.000 list**. Phép so nội dung này được bổ sung bằng kiểm tra đối tượng riêng để phát hiện lỗi dùng chung list rỗng và một phần tử.
## 4. Nhật ký giữ – sửa – loại bỏ

| Phần mã | Giữ / Sửa / Bỏ | Lý do |
|---|---|---|
| Chia đôi bằng `mid`, gọi đệ quy trên hai nửa | Giữ | Đây là cấu trúc đúng của Merge sort |
| Hai chỉ số và list kết quả trong bước trộn | Giữ | Mỗi phần tử được lấy đúng một lần trong một mức trộn |
| `extend` phần còn lại của hai nửa | Giữ | Nửa còn lại đã được xếp, nên có thể thêm trực tiếp |
| Biểu thức so sánh giá độc lập với điểm | Sửa | Chỉ xét giá khi hai điểm bằng nhau |
| `return trips` trong nhánh cơ sở | Sửa | Thay bằng bản chép để mọi đầu vào đều nhận list kết quả mới |
| Lấy bên phải mặc định khi không đứng trước | Bỏ | Cách xử lý này đảo các khóa bằng nhau. Thay bằng kiểm tra bên phải có thật sự đứng trước rồi ưu tiên trái khi hòa |
| Kết luận ba test đã đủ | Bỏ | Bổ sung các tình huống lộ ba lỗi và đối chiếu 1.000 list ngẫu nhiên |

## 5. Giải pháp thứ hai

`rank_trips_v2` dùng `sorted(trips, key=lambda trip: (-trip[3], trip[2]))`. Dấu âm biến điểm giảm dần thành thứ tự tăng dần của khóa, còn giá giữ thứ tự tăng dần. `sorted` tạo list mới và là phép xếp ổn định, nên các chuyến bằng điểm, bằng giá giữ thứ tự đầu vào. Khóa chỉ gồm điểm và giá, đúng với đặc tả giữ thứ tự mở bán khi hòa.

## 6. So sánh hai giải pháp

| Tiêu chí | Merge sort (đã sửa) | Giải pháp thứ hai |
|---|---|---|
| Thời gian (Big-O) | O(n log n) vì chia và trộn qua các mức đệ quy | Xấu nhất O(n log n). Python dùng Timsort, có thể đạt O(n) với dữ liệu đã xếp |
| Bộ nhớ phụ | O(n) cực đại cho các list và O(log n) ngăn xếp đệ quy. Tổng số phần tử được sao chép qua mọi mức có thể là O(n log n) | O(n) cho list kết quả, các khóa và vùng nhớ phục vụ xếp |
| Đo 20.000 chuyến | 33,1753 ms | 5,6867 ms |
| Dễ đọc, bảo trì | Cần kiểm tra riêng bộ so sánh, trường hợp cơ sở và quy tắc hòa khi trộn | Một khóa thể hiện đúng hai tiêu chí. Tính ổn định và tạo list mới được thư viện cung cấp |
| Phù hợp bối cảnh | Hữu ích để học Merge sort hoặc khi cần kiểm soát bước trộn | Phù hợp chức năng xếp hạng trang tuyến vì ngắn gọn và có số đo nhanh hơn |

Phép đo dùng CPython 3.15.2 64-bit, Windows 11 Pro, AMD Ryzen 5 7500F. Dựng một list 20.000 chuyến trước khi tính giờ, dùng `random.Random(20)`. Giá là số nguyên từ 100 đến 500, điểm chọn từ `(4.0, 4.3, 4.5, 4.7, 4.9)`. Hai hàm dùng cùng đầu vào, đo bằng `timeit.repeat` với `number=1`, `repeat=5` và lấy lượt nhanh nhất. Kết quả hai hàm được đối chiếu bằng nhau trước khi đo.

Chọn `rank_trips_v2` cho trang tuyến vì khóa dễ kiểm tra và thời gian đo thấp hơn. Giữ `rank_trips` làm lời giải Merge sort theo yêu cầu bài. Toàn bộ ba test có sẵn vẫn đạt, đồng thời các test bổ sung kiểm tra bộ dữ liệu lộ lỗi, tính ổn định, list mới và 1.000 list ngẫu nhiên cho mỗi giải pháp.

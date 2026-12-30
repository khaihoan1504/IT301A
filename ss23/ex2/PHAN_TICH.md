# Phân tích và thiết kế: lọc lượt bấm lặp khi đặt phòng

## 1. Input / Output

| Hàm | Đầu vào | Trả về khi hợp lệ | Trả về trong các bẫy |
|---|---|---|---|
| `key_of` | Tuple ba chuỗi khách, phòng, ngày | Tuple chuẩn hóa khoảng trắng hai đầu và chữ hoa | Cùng khách, phòng nhưng khác ngày vẫn khác khóa |
| `first_repeat_brute` | `records: list[tuple[str,str,str]]`, `k: int` | Tuple `(i,j)` đầu tiên theo j, i gần j nhất | Không có, k bằng 0 hoặc list rỗng trả None. k âm báo `ValueError("k không được âm")` |
| `first_repeat` | Như vét cạn | Cùng kết quả, dùng dict ghi vị trí gần nhất | Kiểm tra k âm trước khi duyệt, kể cả khi nguồn rỗng |
| `repeats_within` | Nhật ký và k | List các chỉ số j bấm lặp, tăng dần | k = 0 hoặc nguồn rỗng trả `[]`. k âm báo cùng ValueError. Cập nhật vị trí cả khi bản ghi là bấm lặp |
| `clean` | Nhật ký và k | List mới gồm các bản ghi được giữ, theo thứ tự gốc | Dùng set chỉ số để lọc. Nhật ký gốc và cách viết của bản ghi giữ nguyên. k âm được báo qua repeats_within |
| `repeat_line` | Nhật ký và k | Chuỗi tổng số lượt lặp, dòng từ 1, số bản ghi giữ lại | Không có lượt lặp thì ghi rõ. k âm phát sinh ValueError từ hàm tìm |

## 2. Giải pháp 1: vét cạn (các bước, chạy tay k = 2)

B1. Từ chối k âm. Duyệt j từ đầu đến cuối nhật ký.

B2. Chuẩn hóa bản ghi j, dò i từ j-1 lùi về max(0,j-k). Dò ngược giúp bản ghi cùng khóa đầu tiên tìm thấy là bản gần j nhất.

B3. Gặp khóa trùng thì trả `(i,j)` ngay, nên j cũng là vị trí lặp nhỏ nhất. Duyệt hết mà chưa gặp thì trả None.

Đặt A = `(KH07,P204,12/03)`, B = `(KH11,P101,12/03)`, C = `(KH20,P305,13/03)`, D = `(KH07,P204,14/03)`. Chín khóa sau chuẩn hóa là `A, B, A, C, B, D, C, A, A`.

| j | Khóa | Các vị trí dò theo thứ tự với k = 2 | Kết quả |
|---:|---|---|---|
| 0 | A | Không có | Giữ |
| 1 | B | 0 | Giữ |
| 2 | A | 1, 0 | Lặp với 0, hàm first_repeat_brute trả `(0,2)` |
| 3 | C | 2, 1 | Giữ |
| 4 | B | 3, 2 | Giữ |
| 5 | D | 4, 3 | Giữ |
| 6 | C | 5, 4 | Giữ |
| 7 | A | 6, 5 | Giữ |
| 8 | A | 7 | Lặp với 7 |

Các dòng sau j = 2 mô phỏng tiếp quy tắc vét cạn để đối chiếu tất cả vị trí lặp. Hàm tìm lượt đầu dừng ngay ở j = 2. Nếu dùng quy tắc này để liệt kê, kết quả là `[2,8]`.

## 3. Giải pháp 2: từ điển khóa → vị trí gần nhất (các bước, chạy tay k = 2)

B1. Từ chối k âm, tạo dict `last_seen` rỗng.

B2. Duyệt mỗi bản ghi một lần bằng enumerate để có j. Chuẩn hóa khóa rồi lấy vị trí trước đó từ dict.

B3. Nếu đã có vị trí i và j-i <= k, ghi nhận j là bấm lặp. `first_repeat` trả `(i,j)` ngay khi thấy lượt đầu, còn `repeats_within` thêm j vào list kết quả rồi tiếp tục.

B4. Khi tiếp tục duyệt, luôn gán `last_seen[key] = j`, kể cả khi bản ghi vừa xét là bấm lặp.

| j | Khóa | last_seen[khóa] trước khi xét | j - vị trí | Bấm lặp? |
|---|---|---|---|---|
| 0 | A | Chưa có | | Không |
| 1 | B | Chưa có | | Không |
| 2 | A | 0 | 2 | Có |
| 3 | C | Chưa có | | Không |
| 4 | B | 1 | 3 | Không |
| 5 | D | Chưa có | | Không |
| 6 | C | 3 | 3 | Không |
| 7 | A | 2 | 5 | Không |
| 8 | A | 7 | 1 | Có |

Kết quả `[2,8]` tương ứng dòng 3 và 9. `clean` chuyển list vị trí này sang set rồi lọc nguồn, cho bảy bản ghi theo thứ tự cũ.

## 4. Phần việc lặp thừa; vì sao luôn cập nhật vị trí

Vét cạn liên tục đọc và chuẩn hóa lại các bản ghi cũ cho mỗi j. Điều cần biết chỉ là vị trí gần nhất của cùng khóa, nên dict có thể thay toàn bộ đoạn dò này bằng một lần tra cứu trung bình O(1).

Nếu khóa xuất hiện ở 0, 5, 7 với k = 3, bản ghi 5 là đặt thật vì cách 0 quá xa, nhưng phải cập nhật vị trí thành 5 để nhận ra 7 là bấm lặp. Nếu chỉ nhớ lần đầu, hệ thống sẽ bỏ sót.

Với bốn bản ghi cùng khóa liên tiếp và k = 1, kết quả đúng là `[1,2,3]`. Nếu không cập nhật ở vị trí 1 vì đó là bấm lặp, khi xét vị trí 2 sẽ so với 0 và cho kết luận sai. Quy tắc xét trên nhật ký gốc, gồm cả các bản ghi sau đó bị lọc.
## 5. Bảng so sánh

| Tiêu chí | Vét cạn | Từ điển |
|---|---|---|
| Thời gian | Xấu nhất O(n min(k,n)) với k >= 1. k = 0 vẫn duyệt O(n) nhưng không dò bản ghi cũ | O(n) trung bình nhờ tra dict. Khi băm va chạm hàng loạt, xấu nhất có thể O(n²) |
| Bộ nhớ phụ | O(1) ngoài dữ liệu, xem kích thước khóa là cố định | O(u) cho u khóa khác nhau, thêm O(r) nếu trả r vị trí lặp |
| Dễ đọc | Hai vòng lặp, cần chú ý cận cửa sổ và chiều dò | Một vòng lặp, cần nhớ cập nhật vị trí gần nhất |
| Dễ kiểm thử | Đơn giản để làm kết quả đối chiếu trên dữ liệu nhỏ | Đối chiếu với vét cạn và kiểm tra riêng chuỗi lặp, khác ngày, biên k |
| Phù hợp 200.000 bản ghi | Có thể phải so hàng chục tỷ lần | Đạt bộ kiểm tra 200.000 bản ghi trong 2 giây |

Khi không có lượt lặp để dừng sớm, số so sánh của vét cạn là tổng min(j,k) với j từ 0 đến n-1. Với k < n, tổng bằng `kn - k(k+1)/2`. Thay n = 200.000 và k = 150.000 được **18.749.925.000** phép so sánh khóa. Đây là lý do chọn dict cho bản chạy thật và giữ vét cạn để đối chiếu dữ liệu nhỏ.

`clean` gọi hàm tìm một lần rồi tạo set vị trí và lọc list nên có thời gian O(n) trung bình, bộ nhớ O(n). `repeat_line` duyệt các vị trí lặp để tạo dòng tổng, cũng có thời gian O(n) trung bình nếu xem độ dài bản ghi là cố định. Nguồn được đọc nguyên trạng và các hàm trả kết quả riêng.

## 6. Bộ dữ liệu thử

| Đầu vào | Mong đợi | Vét cạn | Từ điển |
|---|---|---|---|
| Chín bản ghi mẫu, k = 2 | Lượt đầu `(0,2)`, tất cả vị trí `[2,8]` | `(0,2)`, mô phỏng tiếp cho `[2,8]` | `(0,2)` và `[2,8]` |
| Khóa ở 0,5,7, các vị trí khác có khóa riêng, k = 3 | `(5,7)`, vị trí lặp `[7]` | `(5,7)` | `(5,7)` và `[7]` |
| Bốn bản ghi cùng khóa, k = 1 | Lượt đầu `(0,1)`, các vị trí `[1,2,3]` | `(0,1)` | `(0,1)` và `[1,2,3]` |
| Cùng khách và phòng, ngày 12/03 và 14/03, k = 5 | Không lặp | None | None và `[]` |
| Hai bản ghi cùng khóa nhưng khác cách viết, k = 1 | `(0,1)` | `(0,1)` | `(0,1)` và `[1]` |
| Ba bản ghi cùng khóa, k = 0 | Không lặp, giữ đủ ba bản ghi | None | None và `[]` |
| Nguồn rỗng, k = 3 | Không lặp, clean trả list mới rỗng | None | None và `[]` |
| k = -1 | Các hàm tìm báo ValueError với đúng thông báo | Đúng `k không được âm` | Đúng `k không được âm` |
| Chín bản ghi mẫu, k = 3, kiểm tra clean | Giữ các vị trí 0,1,3,5,7, nguồn giữ nguyên | Mô phỏng cửa sổ cho cùng các vị trí giữ | Trả đúng năm bản ghi, nguồn giữ nguyên |
| 200.000 bản ghi, khóa lặp lại sau 150.000 vị trí | k = 100.000 không lặp, k = 150.000 có 50.000 lượt lặp | Chỉ ước lượng chi phí, không chạy vét cạn trên bộ lớn | Đúng cả hai kết quả, mục test chạy khoảng 0,29 giây gồm hai lần tìm |

Các dòng dữ liệu nhỏ được kiểm chứng trong bộ test có sẵn. Ngoài 400 bộ đối chiếu của đề, bài làm được kiểm tra thêm trên 400 bộ nhỏ với hạt giống 23, đối chiếu toàn bộ list vị trí lặp bằng cách dò cửa sổ trực tiếp. Các kết quả đều khớp. Kịch bản chạy thử in đúng từng dòng của đề.

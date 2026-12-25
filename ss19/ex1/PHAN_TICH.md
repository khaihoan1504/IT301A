# Phân tích và thiết kế hợp nhất nhật ký giao dịch vé

## 1. Input / Output

| Hàm | Đầu vào (kiểu dữ liệu) | Trả về khi hợp lệ | Trả về trong các bẫy |
|---|---|---|---|
| `merge_logs` | Hai `list[tuple[str, str, str, str]]`, mỗi tuple gồm thời điểm, mã giao dịch, loại, mã vé. Hai list đã xếp theo thời điểm | Tuple `(merged, dropped)`, trong đó `merged` là list mới, `dropped` là số bản ghi bỏ trùng | Cùng giờ lấy A trước. Mã đã gặp bị bỏ dù hai bản không nằm cạnh nhau. Phần còn lại của một máy chủ vẫn kiểm tra trùng. Hai list rỗng trả `([], 0)`. Dữ liệu nguồn giữ nguyên |
| `valid_tickets` | Nhật ký đã hợp nhất, cùng kiểu bản ghi như trên | Tuple `(active, warnings)` gồm list mã vé theo thứ tự bán và list chuỗi cảnh báo | Bán lại vé đang hiệu lực, hủy vé chưa hiệu lực và loại lạ chỉ thêm cảnh báo. Vé hủy rồi bán lại được đặt ở cuối thứ tự bán mới. Nhật ký rỗng trả `([], [])` |
| `report` | Hai nhật ký đầu vào | List các dòng, bắt đầu bằng `Giao dịch: <n> \| Bỏ trùng: <d> \| Vé còn hiệu lực: <v>`, sau đó là các dòng `Cảnh báo ...` | Hai nguồn rỗng trả `["Giao dịch: 0 \| Bỏ trùng: 0 \| Vé còn hiệu lực: 0"]`. Các lệnh bất thường vẫn tính vào số giao dịch đã hợp nhất |

## 2. Giải thuật merge_logs, cách bỏ trùng và lưu đồ

B1. Tạo list kết quả rỗng, tập `seen` rỗng, bộ đếm bỏ trùng bằng 0 và hai chỉ số `i = j = 0`.

B2. Khi còn bản ghi ở ít nhất một nguồn, chọn A nếu B đã hết hoặc A còn dữ liệu và thời điểm của A nhỏ hơn hoặc bằng B. Dấu bằng bảo đảm mọi bản ghi A cùng giờ được xét trước B. Trường hợp còn lại chọn B.

B3. Tăng chỉ số của nguồn vừa lấy. Nếu mã giao dịch đã có trong `seen`, tăng số bản bỏ. Nếu chưa có, thêm mã vào `seen` và thêm bản ghi vào kết quả.

B4. Lặp B2 đến khi cả hai nguồn hết rồi trả kết quả và số bản bỏ. Phần dư được xử lý trong cùng vòng lặp nên luôn qua bước kiểm tra trùng.

Chỉ so với bản ghi vừa giữ là chưa đủ. Chẳng hạn A có `G01`, `G02` cùng giờ, còn B có `G01` cùng giờ đó. Thứ tự xét sẽ là `G01(A), G02(A), G01(B)`. Bản trùng cuối cách bản gốc một giao dịch, nên phải tra toàn bộ các mã đã gặp bằng `set`.

```mermaid
flowchart TD
    A([Bắt đầu]) --> B[Khởi tạo i, j, seen, kết quả và bộ đếm]
    B --> C{Còn bản ghi ở A hoặc B?}
    C -- Không --> D([Trả kết quả và số bản bỏ])
    C -- Có --> E{B hết hoặc A còn và giờ A nhỏ hơn hoặc bằng B?}
    E -- Có --> F[Lấy A và tăng i]
    E -- Không --> G[Lấy B và tăng j]
    F --> H{Mã đã có trong seen?}
    G --> H
    H -- Có --> I[Tăng số bản bỏ]
    H -- Không --> J[Thêm mã vào seen và giữ bản ghi]
    I --> C
    J --> C
```

## 3. Chạy tay merge_logs

Hai chỉ số trong bảng là giá trị trước khi lấy bản ghi, bắt đầu từ 0. Kịch bản có 4 bản ghi ở A và 5 bản ghi ở B.

| i | j | Bản ghi lấy | Giữ / bỏ |
|---|---|---|---|
| 0 | 0 | A, G01, 07:00:05 | Giữ G01 |
| 1 | 0 | B, G01, 07:00:05 | Bỏ, đã có G01 |
| 1 | 1 | A, G02, 07:00:09 | Giữ G02, cùng giờ ưu tiên A |
| 2 | 1 | B, G03, 07:00:09 | Giữ G03 |
| 2 | 2 | A, G04, 07:02:00 | Giữ G04 |
| 3 | 2 | B, G04, 07:02:00 | Bỏ, đã có G04 |
| 3 | 3 | B, G05, 07:03:10 | Giữ G05 |
| 3 | 4 | A, G06, 07:05:30 | Giữ G06 |
| 4 | 4 | B, G07, 07:07:00 | Giữ G07, A đã hết |

Kết quả có 7 giao dịch, bỏ 2 bản. Khi duyệt vé, V101 được bán rồi hủy, V102 và V103 còn hiệu lực. Ba cảnh báo lần lượt thuộc G05, G06 và G07.

## 4. Bộ dữ liệu thử

| Đầu vào | Kết quả mong đợi | Kết quả chạy thật |
|---|---|---|
| Nhật ký A và B trong kịch bản mẫu | Thứ tự `G01, G02, G03, G04, G05, G06, G07`, bỏ 2, còn `V102, V103` và ba cảnh báo đúng đề | Thứ tự và số bỏ trùng đúng, vé còn `V102, V103`, đủ ba cảnh báo |
| A chứa G01 rồi G02 cùng `07:00:00`, B chứa G01 cùng giờ | Giữ `G01, G02`, bỏ 1 dù G01 không nằm liền nhau khi xét | Giữ `G01, G02`, bỏ 1 |
| A rỗng, B chứa G01, G02, G01 cùng giờ | Giữ `G01, G02`, bỏ 1 trong phần dư của B | Giữ `G01, G02`, bỏ 1 |
| A chứa G01, G02, G01 cùng giờ, B rỗng | Giữ `G01, G02`, bỏ 1 trong phần dư của A | Giữ `G01, G02`, bỏ 1 |
| A rỗng, B chứa hai giao dịch khác mã G01 và G02 | List mới có hai bản ghi của B, bỏ 0 | Hai bản ghi đúng thứ tự, bỏ 0 |
| Cả hai nguồn rỗng | `([], 0)`, list mới và báo cáo có tất cả số đếm bằng 0 | `([], 0)`, các kiểm tra đối tượng mới và báo cáo đều đạt |
| Bán V01, bán V02, hủy V01, bán lại V01 theo giờ tăng | Vé hiệu lực theo thứ tự `V02, V01`, không cảnh báo | `(["V02", "V01"], [])` |
| Giữ bản sao hai nguồn rồi gọi `report` với dữ liệu mẫu | Hai nguồn bằng bản sao sau khi gọi | Hai phép so sánh đều `True` |
| Bộ test dùng khoảng 48.000 bản ghi mỗi nguồn | Kết quả đúng thứ tự, số giữ cộng số bỏ bằng tổng đầu vào, trộn dưới 2 giây | Mục test đạt trong khoảng 0,06 giây, gồm cả chuẩn bị dữ liệu |

## 5. Độ phức tạp

Gọi n, m là số bản ghi của hai nguồn, u là số giao dịch khác mã và t là số giao dịch sau hợp nhất. Mỗi lượt tăng đúng một chỉ số nên `merge_logs` xét đúng n + m bản ghi. Tra và thêm vào `set` mất O(1) trung bình, vì vậy tổng thời gian trung bình là O(n + m), bộ nhớ phụ O(u) cho tập mã đã gặp, cùng O(u) cho list kết quả. Trong trường hợp băm bị va chạm hàng loạt, thời gian tra có thể tăng và tổng thời gian xấu nhất có thể lên O((n + m)²).

Nối hai list rồi xếp lại có cận thời gian xấu nhất O((n + m) log(n + m)), sau đó vẫn cần một lượt bỏ trùng. `sorted` của Python có thể tận dụng hai đoạn đã xếp và chạy nhanh hơn cận xấu nhất trên dữ liệu này. Cách trộn trực tiếp vẫn thể hiện rõ yêu cầu chọn A khi cùng giờ và duyệt mỗi bản ghi một lần.

`valid_tickets` lưu vé hiệu lực bằng `dict`, sử dụng thứ tự chèn của Python. Bán vé mới thì thêm khóa, hủy thì xóa khóa. Nếu bán lại sau hủy, khóa được chèn ở cuối. Tra, thêm và xóa đều O(1) trung bình, nên duyệt t giao dịch mất O(t) trung bình. Bộ nhớ O(v + w), trong đó v là số vé hiệu lực lớn nhất trong quá trình duyệt và w là số cảnh báo, kèm list vé trả về.

Nếu chỉ giữ vé trong list, kiểm tra trùng và xóa phải duyệt list nên có thể mất O(t²). Dùng `dict` như bài làm giúp cải thiện các thao tác này và vẫn giữ đúng thứ tự bán. `report` gồm trộn, kiểm tra vé và tạo các dòng, nên có thời gian trung bình O(n + m) khi xem độ dài bản ghi là cố định.

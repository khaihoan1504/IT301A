# Phân tích và thiết kế: chế độ "Phát ngược"

## 1. Input / Output

| Hàm | Đầu vào (kiểu dữ liệu) | Trả về | Danh sách gốc sau khi gọi | Trong các bẫy |
|---|---|---|---|---|
| `reversed_copy(playlist)` | Một Playlist liên kết đơn hợp lệ, mã bài là chuỗi | Playlist mới có cùng giá trị theo thứ tự ngược; head/tail/size đúng | Giữ nguyên đúng các node và liên kết cũ; không dùng chung node với bản sao | Rỗng: Playlist mới rỗng; một bài: một node mới độc lập; thêm vào mỗi bên không ảnh hưởng bên kia |
| `reverse_in_place(playlist)` | Một Playlist liên kết đơn hợp lệ | None | Giữ chính Playlist và đúng các node cũ, đổi chiều next cùng head/tail; size không đổi | Rỗng: head=tail=None; một bài: head is tail; thêm tiếp vẫn đúng; đảo hai lần về node/thứ tự cũ |

Không chép các bài sang list/tuple/dict/chuỗi và không dùng đệ quy trong hai hàm. Lớp Node và Playlist cùng các phương thức có sẵn giữ nguyên. Mã bài là chuỗi bất biến, nên bản sao có thể tham chiếu cùng giá trị chuỗi nhưng phải tạo node mới; điều kiện độc lập ở đây là không dùng chung node hoặc liên kết.

## 2. Giải pháp 1

Ý tưởng: tạo Playlist mới rỗng, duyệt danh sách gốc từ đầu đến cuối. Mỗi lần đọc một bài, tạo node mới và chèn vào đầu bản sao, nên những bài đọc sau xuất hiện trước. Node mới đầu tiên sẽ là tail của bản sao và next của nó là None; danh sách gốc chỉ được đọc.

Hình minh họa:

```text
Gốc: head → A → B → C → D → None; tail=D

Đọc A: bản sao head → A' → None; tail=A'
Đọc B: bản sao head → B' → A' → None; tail=A'
Đọc C: bản sao head → C' → B' → A' → None; tail=A'
Đọc D: bản sao head → D' → C' → B' → A' → None; tail=A'

A', B', C', D' là các node mới, khác A, B, C, D.
Gốc vẫn: A → B → C → D → None
```

Mã giả:

```text
result=Playlist(); current=playlist.head
trong khi current khác None:
    node=Node(current.value, result.head)
    result.head=node
    nếu result.tail=None: result.tail=node
    result.size += 1
    current=current.next
trả result
```

Bất biến: sau khi đọc k node đầu của gốc, result chứa đúng k node mới theo thứ tự đảo của đoạn đã đọc. Mỗi bước chỉ chèn đầu O(1), tổng O(n). Nếu cứ tìm node cuối để lấy ngược từ gốc thì phải duyệt lặp, có thể O(n²); thuật toán trên tránh việc đó.

## 3. Giải pháp 2

Ý tưởng: đảo trực tiếp từng liên kết bằng previous, current và following. Trước khi đổi current.next phải lưu following=current.next để vẫn đi tới phần chưa xử lý; sau đó current.next=previous rồi tiến các con trỏ. Đầu cũ trở thành tail mới, head mới là previous khi current đi hết danh sách; không đổi size.

Hình minh họa:

```text
Trước: head → A → B → C → D → None; tail=D

Sau 1: None ← A    B → C → D → None
Sau 2: None ← A ← B    C → D → None
Sau 3: None ← A ← B ← C    D → None
Sau 4: None ← A ← B ← C ← D

Kết thúc: head → D → C → B → A → None; tail=A
```

Mã giả:

```text
previous=None; current=playlist.head
playlist.tail=playlist.head
trong khi current khác None:
    following=current.next
    current.next=previous
    previous=current
    current=following
playlist.head=previous
không trả giá trị (None)
```

Bất biến: previous là đầu đoạn đã đảo; current là đầu đoạn chưa đảo. Lưu following trước khi đổi chiều giúp không mất phần đuôi. Vòng đầu đặt next của đầu cũ về None nên tail mới luôn kết thúc đúng. Rỗng thì vòng lặp không chạy và cả hai đầu vẫn None; một bài chỉ có một lần đổi next về None.

## 4. So sánh

| Tiêu chí | Giải pháp 1 | Giải pháp 2 |
|---|---|---|
| Thời gian (Big-O) | O(n), mỗi node gốc đọc một lần và tạo một node mới | O(n), mỗi next đổi chiều một lần |
| Bộ nhớ dùng thêm (Big-O) | O(n) cho node kết quả, O(1) biến phụ ngoài kết quả | O(1), chỉ các biến con trỏ, không node mới |
| Giữ nguyên danh sách gốc? | Có, giữ đúng cả node lẫn thứ tự gốc | Không giữ thứ tự gốc; giữ đúng các node cũ và số lượng |
| Dễ đọc, dễ bảo trì | Chèn đầu bản sao khá trực tiếp, cần đặt tail lần đầu | Cần lưu following trước khi đổi next và cập nhật cả head/tail |
| Phù hợp với bối cảnh | Xem trước độc lập để người dùng còn có thể hủy | Áp dụng trực tiếp, tiết kiệm bộ nhớ trên điện thoại |

Giải pháp cho nút "Xem trước" và lý do: dùng reversed_copy vì phải giữ nguyên Playlist đang sử dụng và có thể bỏ bản xem trước mà không khôi phục liên kết gốc. Chi phí O(n) node mới là đánh đổi cần thiết cho hai danh sách độc lập.

Giải pháp cho nút "Áp dụng" và lý do: dùng reverse_in_place vì quyết định đổi thứ tự đã được xác nhận; chỉ cần chỉnh các next, head và tail. O(1) bộ nhớ phụ phù hợp danh sách dài, không cần tạo bản sao rồi thay head; cách thay head bằng bản sao cũng vi phạm yêu cầu giữ node.

Với 10.000 bài, số node tạo thêm của từng giải pháp: reversed_copy tạo đúng **10000 node** và một đối tượng Playlist mới; reverse_in_place tạo **0 node**, giữ Playlist gốc. Hai test bổ sung kiểm chứng bằng cách đếm lời gọi Node khi sao chép và thay constructor Node bằng hàm báo lỗi khi đảo tại chỗ. Cả hai test đều đạt, không cần tăng giới hạn đệ quy vì hai thuật toán đều lặp.

## 5. Chạy tay: đảo tại chỗ ZM001 -> ZM002 -> ZM003

| Sau vòng lặp | Các biến con trỏ | Các liên kết lúc này |
|---|---|---|
| Trước vòng lặp | previous=None; current=ZM001; following chưa gán; tail=ZM001 | head cũ → ZM001 → ZM002 → ZM003 → None |
| 1 | following=ZM002; previous=ZM001; current=ZM002 | ZM001 → None; đoạn chưa đảo ZM002 → ZM003 → None |
| 2 | following=ZM003; previous=ZM002; current=ZM003 | ZM002 → ZM001 → None; đoạn chưa đảo ZM003 → None |
| 3 | following=None; previous=ZM003; current=None | ZM003 → ZM002 → ZM001 → None |

Sau vòng lặp: head=previous=ZM003, tail=ZM001, tail.next=None, size vẫn bằng 3. Trong các bước trung gian head cũ chưa được đổi; chỉ sau vòng lặp mới gán head mới. Thêm ZM004 sau đó nối vào tail=ZM001 và cho chuỗi ZM003→ZM002→ZM001→ZM004→None, không mất bài.

Kiểm chứng ngày 10/12/2026 bằng Python 3.15: 8 test gốc và 2 test bổ sung ex2 đều đạt. Các ca gốc kiểm tra node không dùng chung khi sao chép, node cũ được giữ khi đảo tại chỗ, tail đúng khi thêm tiếp, rỗng/một bài, đảo hai lần và mã lặp. Đoạn chạy thử dao_nguoc.py được đối chiếu với đủ 8 dòng README. Chạy pytest cho cả hai bài đạt tổng **24 passed** (15 test gốc, 9 bổ sung).

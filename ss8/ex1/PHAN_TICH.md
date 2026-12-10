# Phân tích và thiết kế: hàng chờ phát nhạc Zing MP3

## 1. Input / Output

| Chức năng | Đầu vào (kiểu dữ liệu) | Trả về khi hợp lệ | Trả về trong các bẫy |
|---|---|---|---|
| `add_song(code, title)` | Hai chuỗi mã và tên; strip hai đầu, mã chuyển upper | Thêm node cuối, size tăng 1; `Đã thêm: <MÃ> - <TÊN>` | Mã đã có: `Bài <MÃ> đã có trong hàng chờ.`, không đổi node/liên kết/size |
| `play_next()` | Không có đối số ngoài self | Bỏ node đầu, size giảm 1; `Đang phát: <MÃ> - <TÊN>` | Rỗng: `Hàng chờ đang trống, không có bài để phát.`; phát node cuối thì head=tail=None |
| `remove_song(code)` | Chuỗi mã cần bỏ, strip và upper | Gỡ đúng node có mã đó, size giảm 1; `Đã bỏ: <MÃ> - <TÊN>` | Không có: `Không tìm thấy bài <MÃ> trong hàng chờ.`, trạng thái giữ nguyên; bỏ cuối phải lùi tail |
| `to_lines()` | Không có đối số ngoài self | List chuỗi `1. <MÃ> - <TÊN>`, ... theo thứ tự sẽ phát | Rỗng: `["Hàng chờ đang trống."]`; chỉ đọc, không thay đổi hàng chờ |

Mọi phương thức trả dữ liệu/thông báo, không gọi input/print. Node.value giữ đúng chuỗi hiển thị theo yêu cầu; thêm thuộc tính code đã chuẩn hóa để so mã không phụ thuộc dấu phân cách trong tên. Các bài được lưu bằng node liên kết, không dùng list Python để lưu hàng chờ; list chỉ dùng trong to_lines.

Bất biến sau mỗi thao tác: size bằng số node đi tới được từ head; rỗng thì head và tail cùng None; không rỗng thì tail là node cuối và tail.next=None. Mã trong hàng chờ không trùng nhau. Có thêm set _codes chứa mã đang chờ để kiểm tra trùng trung bình O(1); set này là chỉ mục phụ, không giữ thứ tự phát và không thay thế danh sách liên kết.

Chuẩn hóa ví dụ: add_song("  zm002 "," Mưa đêm ") lưu `ZM002 - Mưa đêm`. Hai lần thêm cùng mã nhưng khác tên vẫn là trùng. Sau khi phát hoặc bỏ một mã phải xóa nó khỏi _codes để có thể thêm lại bài đó về sau. Không bổ sung ràng buộc mã/tên ngoài những điều đề đã yêu cầu.

## 2. Giải pháp cho remove_song

Hình vẽ ba trường hợp (bỏ bài đầu, bỏ bài giữa, bỏ bài cuối) và các liên kết phải sửa:

Duyệt bằng hai biến previous và current: previous luôn đứng ngay trước current, trừ khi current là head thì previous=None. So current.code với mã đã chuẩn hóa; nếu khác, dịch cả hai con trỏ sang phải. Dừng ngay khi tìm thấy, hoặc current=None nghĩa là không có.

```text
Ban đầu: head → A → B → C → None; tail=C

1. Bỏ bài đầu A:
   previous=None, current=A
   head = current.next
   head → B → C → None; tail=C
   Gỡ liên kết của A: A → None

2. Bỏ bài giữa B:
   previous=A, current=B
   previous.next = current.next
   head → A ─────→ C → None; tail=C
   Gỡ liên kết của B: B → None

3. Bỏ bài cuối C:
   previous=B, current=C
   previous.next = None; tail = previous
   head → A → B → None; tail=B
   C → None
```

Nếu chỉ có A, previous=None và current vừa là head vừa là tail: cập nhật head=current.next=None, tail=previous=None, size=0. Sau mọi lần gỡ thành công, giảm size đúng một lần và bỏ mã khỏi chỉ mục. Không tìm thấy thì không chỉnh liên kết, size hoặc chỉ mục.

Bẫy bỏ cuối rồi thêm: A→B→C, bỏ C làm tail=B; thêm D nối B.next=D, tail=D nên nhận A→B→D. Nếu quên cập nhật tail, D sẽ bị nối vào C đã bị gỡ và không thể đi tới từ head.

## 3. Mã giả

### add_song

```text
code = strip(code).upper(); title = strip(title)
nếu code trong _codes:
    trả "Bài <code> đã có trong hàng chờ."
node = Node("<code> - <title>"); node.code = code
nếu tail=None: head=node
ngược lại: tail.next=node
tail=node
size += 1; thêm code vào _codes
trả "Đã thêm: <node.value>"
```

Phần nối node luôn O(1) vì đã có tail. Nếu duyệt cả hàng chờ để kiểm tra trùng thì toàn add_song sẽ O(n); chỉ mục mã phụ giúp phép kiểm tra trùng trung bình O(1), phù hợp thao tác thêm nhanh. Set có chi phí băm/resize nên đây là cận trung bình/amortized, không phải cam kết worst-case O(1) của bảng băm.

### remove_song

```text
code = strip(code).upper()
previous=None; current=head
trong khi current khác None:
    nếu current.code == code:
        nếu previous=None: head=current.next
        ngược lại: previous.next=current.next
        nếu current là tail: tail=previous
        size -= 1; xóa code khỏi _codes
        current.next=None
        trả "Đã bỏ: <current.value>"
    previous=current; current=current.next
trả "Không tìm thấy bài <code> trong hàng chờ."
```

play_next không cần duyệt: lưu node=head, dời head=node.next, nếu rỗng thì tail=None, giảm size, xóa mã và tách node cũ khỏi hàng chờ. to_lines duyệt từ head, tăng số thứ tự từ 1 đến size và append chuỗi vào list kết quả.

## 4. Big-O thời gian (n là số bài đang chờ)

| Chức năng | Big-O | Lý do |
|---|---|---|
| `add_song` | O(1) trung bình/amortized theo n | Tra chỉ mục mã và nối trực tiếp sau tail; tạo một node, không duyệt hàng chờ |
| `play_next` | O(1) trung bình theo n | Dời head, sửa tail nếu hết, xóa mã khỏi chỉ mục; phần đổi liên kết luôn O(1) |
| `remove_song` | O(n) xấu nhất | Có thể duyệt hết n node để tìm previous/current; khi đã tìm được thì gỡ liên kết O(1) |
| `to_lines` | O(n), chưa tính độ dài văn bản | Đọc từng node một lần, tạo n dòng theo thứ tự |

Các cận coi mã/tên có độ dài nhỏ; chuẩn hóa, băm mã và tạo thông báo còn phụ thuộc độ dài chuỗi nếu xét tổng quát. Hàng chờ có O(n) node và chỉ mục mã O(n) mục; to_lines tạo thêm O(n) dòng kết quả. Các thao tác sửa liên kết chỉ dùng O(1) biến con trỏ.

Kiểm chứng ngày 10/12/2026 bằng Python 3.15: 7 test gốc và 7 test bổ sung của ex1 đều đạt. Bổ sung các ca gỡ đầu/giữa/cuối rồi thêm lại mã, gỡ node duy nhất rồi thêm tiếp, thêm lại mã đã phát, trùng mã khác tên và không đổi liên kết khi bỏ mã không có. Đoạn chạy thử hang_cho.py được đối chiếu với toàn bộ 16 dòng của README.

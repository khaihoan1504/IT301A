# Phân tích và thiết kế: hành trình Vietnam Airlines

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| 1. Xem | Route đang dùng, mỗi node chứa mã sân bay | Chuỗi `HAN -> DAD -> SGN -> PQC -> None` | Rỗng: `None`; chỉ đọc, không thay đổi node |
| 2. Thêm sân bay | Chuỗi mã, strip và upper, đúng 3 chữ A–Z | `Đã thêm <MÃ>.`; add_airport trả mã | Sai: `Lỗi: Mã sân bay phải gồm 3 chữ cái`; trùng điểm cuối: `Lỗi: Sân bay trùng với điểm cuối hành trình` |
| 3. Đảo chiều | Menu phụ chọn 1/2 | `Chiều về: ...`; đảo ngay trên Route đang có | Menu phụ sai: `Lựa chọn không hợp lệ.`; rỗng/một điểm đều an toàn; không tạo node mới |
| 4. Đo | n=1000,2000,4000 | Bảng ms/lần cho hai giải pháp | Dữ liệu mới cho mỗi lần đảo, không tính thời gian tạo |
| 5. Thoát | Chuỗi `5` | `Chúc quý khách thượng lộ bình an!` | Dừng vòng lặp |

Menu chính sai: `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.` Không thêm quy tắc cấm lặp sân bay ở mọi nơi: chỉ điểm mới trùng tail hiện tại mới bị từ chối theo đề. Ví dụ hành trình có HAN ở đầu vẫn được thêm HAN nếu điểm cuối khác HAN. Chuẩn hóa trước khi so điểm cuối; lỗi không đổi head, tail hoặc các liên kết.

Node, Route, make_route, make_big_route và show_menu có sẵn được giữ nguyên. Hàm nghiệp vụ không input/print. Hai hàm đảo không dùng list, không tạo node mới, giữ đúng identity các node, không đổi giá trị của node; chỉ thay next, head và tail. Hai hàm hoàn thành với None, kết quả nằm ngay trên route.

## 2. Luồng chương trình

1. Tạo hành trình mẫu bằng make_route, lặp in menu và đọc lựa chọn chuỗi.
2. Chọn 1 in to_text; chọn 2 đọc mã, kiểm tra định dạng/điểm cuối rồi nối bằng add_last; chọn 3 đọc menu phụ, đảo bằng bản được chọn và in hành trình hiện tại.
3. Chọn 4 gọi benchmark trên dữ liệu giả lập mới; chọn 5 in lời chào và break. Bắt ValueError, in `Lỗi: ...`, quay lại menu; EOF/Ctrl+C kết thúc gọn.
4. Các lần đảo dùng chính trạng thái hiện tại: mẫu đảo thành PQC→SGN→DAD→HAN, thêm CXR thành PQC→SGN→DAD→HAN→CXR, đảo tiếp thành CXR→HAN→DAD→SGN→PQC. Không khôi phục ngầm hành trình mẫu.

## 3. Hai giải pháp

### Giải pháp 1

Lấy lần lượt node cuối của đoạn còn lại rồi nối vào cuối chuỗi kết quả. Vì liên kết chỉ đi tới, mỗi lần phải duyệt lại từ remaining_head để tìm node cuối và node ngay trước nó. Khi lấy node cuối, cắt previous.next=None; chuỗi kết quả dùng chính các node vừa tách, không cấp phát node hay lưu qua list.

```text
Ban đầu:
  phần còn: HAN → DAD → SGN → PQC → None
  kết quả: None
Lấy PQC:
  phần còn: HAN → DAD → SGN → None
  kết quả: PQC → None
Lấy SGN:
  phần còn: HAN → DAD → None
  kết quả: PQC → SGN → None
Lấy DAD:
  phần còn: HAN → None
  kết quả: PQC → SGN → DAD → None
Lấy HAN:
  phần còn: None
  kết quả: PQC → SGN → DAD → HAN → None
```

```text
remaining_head = route.head
reversed_head = reversed_tail = None
khi remaining_head khác None:
    previous = None; current = remaining_head
    đi tới node cuối, cập nhật previous/current
    nếu previous=None: remaining_head=None
    ngược lại: previous.next=None
    nếu kết quả rỗng: reversed_head=current
    ngược lại: reversed_tail.next=current
    reversed_tail=current
route.head=reversed_head; route.tail=reversed_tail
```

Số node xét ở các lượt là n,(n−1),...,1: tổng n(n+1)/2. Nếu chỉ đếm bước tiến theo next trong vòng tìm cuối thì là (n−1)+...+0=n(n−1)/2. Với 4 điểm: 10 lượt xét node và 6 bước tiến theo next. Thời gian Θ(n²), chỉ O(1) con trỏ phụ. Mỗi node vào kết quả đúng một lần, nhưng phần còn lại bị duyệt nhiều lần.

### Giải pháp 2

Duyệt một lượt và đổi chiều từng liên kết. Giữ previous là đầu đoạn đã đảo, current là đầu đoạn chưa đảo; phải lưu following=current.next trước khi gán current.next=previous. Đầu cũ trở thành tail mới; sau khi duyệt hết gán head=previous.

```text
Ban đầu: None    HAN → DAD → SGN → PQC → None
Vòng 1:  None ← HAN    DAD → SGN → PQC → None
Vòng 2:  None ← HAN ← DAD    SGN → PQC → None
Vòng 3:  None ← HAN ← DAD ← SGN    PQC → None
Vòng 4:  None ← HAN ← DAD ← SGN ← PQC
Kết thúc: head=PQC → SGN → DAD → HAN → None; tail=HAN
```

```text
previous=None; current=route.head
route.tail=route.head
khi current khác None:
    following=current.next
    current.next=previous
    previous=current
    current=following
route.head=previous
```

Mỗi node xét đúng một lần, đúng n lần đổi next; thời gian Θ(n), O(1) bộ nhớ phụ. Vòng đầu đặt next của đầu cũ thành None, nên tail mới đúng. Nếu quên following, sau khi đổi chiều sẽ mất đường đi tới phần chưa xử lý. Nếu quên tail, thêm sân bay sau đảo có thể nối sai và làm mất một đoạn.

Danh sách rỗng: tail cũ được đặt thành head=None, vòng lặp không chạy, head cuối None. Một node: head và tail cùng node, next=None. Hai node, số điểm lẻ, mã lặp hoặc đảo hai lần đều giữ các node cũ và không cần trường hợp sửa giá trị riêng.

## 4. So sánh

| Tiêu chí | Giải pháp 1 | Giải pháp 2 |
|---|---|---|
| Tốc độ (Big-O, số đo) | Θ(n²), n=4000: 374.918 ms | Θ(n), n=4000: 0.285 ms |
| Bộ nhớ phụ | O(1) con trỏ, không tạo node | O(1) con trỏ, không tạo node |
| Độ dễ đọc | Dễ hình dung lấy cuối, nhưng có hai chuỗi tạm và vòng lặp lồng nhau | Ít bước hơn, cần hiểu thứ tự lưu following và đổi next |
| Dễ bảo trì | Phải xử lý previous=None và nối kết quả đúng | Phải cập nhật tail/head, tránh mất phần chưa đảo |
| Phù hợp hệ thống đặt vé | Minh họa hoặc dữ liệu rất nhỏ; kiểm thử tải chậm | Phù hợp kiểm thử tải và yêu cầu giữ tham chiếu node |

Phiên bản Python, máy đo: Python 3.15.0, Windows 10 build 19044, Intel Core i5-6300U @ 2.40 GHz; ngày 10/12/2026. Chạy `benchmark((1000,2000,4000), number=5)`, trung bình 5 lượt, ms/lượt. Mỗi lượt dựng hai make_big_route(n) mới ngoài timeit, mỗi giải pháp nhận một hành trình mới; không tính cấp phát dữ liệu vào thời gian đảo.

| n | Giải pháp 1 (ms) | Giải pháp 2 (ms) |
|---|---|---|
| 1.000 | 17.65444 | 0.05746 |
| 2.000 | 91.59406 (x5.19) | 0.13244 (x2.30) |
| 4.000 | 374.91816 (x4.09) | 0.28454 (x2.15) |

Lựa chọn và lý do: dùng giải pháp 2 vì xét n node thay vì n(n+1)/2 lượt, vẫn giữ node và chỉ cần O(1) biến phụ. Tỉ lệ đo thực tế có nhiễu tải máy nên không nhất thiết đúng 4 và 2 khi gấp đôi n. Đo riêng bản nhanh trên 200000 điểm mất 0.012310 giây, đầu mới 199999, cuối mới 0 và tail.next=None; số đo này không tính thời gian tạo hành trình.

Đã chạy `python kiem_tra.py` bằng Python 3.15, đạt **7/7 mục**, gồm hai bản trên 200 hành trình ngẫu nhiên, identity node, hành trình rỗng/một/hai/lẻ điểm, đảo hai lần, thêm sau đảo, mã sai/trùng cuối, benchmark và menu. Bộ kiểm tra gốc cùng các hàm/lớp Có sẵn được giữ nguyên.

# Phản biện mã do AI viết: mảng động lưu đơn giao ghép

## 1. Các bộ dữ liệu thử

Trước khi sửa đã lưu riêng mã AI gốc và chạy các ca dưới đây; sau khi sửa chạy lại cùng ca. Mảng đầu vào được dựng bằng append đã có sẵn để lỗi extend không che khuất lỗi của phương thức khác. X là mã cần tìm/xóa; A, B là mã khác. extend trả None khi thành công; mọi phương thức giữ thứ tự phần tử còn lại.

| Bộ | Dữ liệu | Phương thức | Kết quả đúng | Kết quả của mã AI | Đúng / Sai | Sau khi sửa |
|---|---|---|---|---|---|---|
| 1 | Đã có GF00, lô GF01..GF10 | extend | Đủ 11 mã, _size=11, _capacity≥11 | IndexError khi ghi GF02; chỉ còn GF00,GF01, size=2, capacity=2 | Sai: lô lớn | Đúng, 11 mã, capacity=16 |
| 2 | Rỗng, lô [A,B,C] | extend | [A,B,C], size=3, capacity≥3 | IndexError khi ghi C; [A,B], size=2, capacity=2 | Sai: ca tối thiểu thiếu dung lượng | Đúng, [A,B,C], capacity=4 |
| 3 | Mảng rỗng, tìm X | index_of | ValueError | Trả −1 | Sai: trái đặc tả | Đúng, ValueError |
| 4 | [X,X] | remove_all(X) | Trả 2, [] | Trả 1, [X] | Sai: bỏ sót liền nhau | Đúng, trả 2, [] |
| 5 | [A,X,X] | remove_all(X) | Trả 2, [A] | Trả 1, [A,X] | Sai: liền nhau ở cuối | Đúng, trả 2, [A] |
| 6 | [X,X,X,X] | remove_all(X) | Trả 4, [] | Trả 2, [X,X] | Sai: toàn bộ trùng | Đúng, trả 4, [] |
| 7 | [A,B] | remove_all(X) | Trả 0, giữ [A,B] | Trả 0, [A,B] | Đúng | Đúng, như dự đoán |
| 8 | [X,A,X] | index_of(X) | Trả 0, không đổi mảng | Trả 0 | Đúng | Đúng, trả lần đầu 0 |
| 9 | Mảng rỗng | remove_all(X) | Trả 0, [] | Trả 0, [] | Đúng | Đúng, trả 0 |
| 10 | [A], lô [] | extend | Giữ [A], không đổi mảng nền | Giữ [A] | Đúng | Đúng, không cấp phát lại |

Các kỳ vọng được xác định trước khi chạy. Các ca 4–7,9 cũng được chạy với remove_all_fast và phải có cùng kết quả. Kiểm tra thêm mọi ô _data từ _size tới _capacity−1 đều None, dung lượng và đối tượng mảng nền không đổi sau xóa. Mã không có cũng được thử trên mảng có A,B; mảng 200000 đơn xen kẽ X/Y được thử với bản nhanh.

## 2. Các lỗi tìm được

| Lỗi | Bộ dữ liệu làm lộ lỗi | Dòng lệnh gây lỗi | Nguyên nhân |
|---|---|---|---|
| 1. extend tăng chưa đủ | Bộ 1,2 | `self._resize(2 * self._capacity)` | Chỉ gấp đôi một lần, không bảo đảm chứa toàn bộ size+len(values); lỗi còn để lại lô đã thêm dở |
| 2. index_of trả sai khi không có | Bộ 3 | `return -1` | Đặc tả yêu cầu ValueError, ba test AI chỉ thử mã có sẵn |
| 3. remove_all bỏ sót | Bộ 4,5,6 | `j += 1` sau pop | Phần tử kế tiếp dồn vào chính j nhưng j đã tăng, nên không được kiểm tra |

### Chạy tay lỗi 1

Ca nhỏ nhất: mảng rỗng capacity=1, extend([A,B,C]). Lô 2 phần tử vẫn vừa sau khi gấp đôi; 3 phần tử là lô nhỏ nhất làm thiếu dung lượng. j trong bảng là thứ tự phần tử lô để chạy tay; mã gốc dùng `for value in values`.

| Bước | j | _size | _capacity | _data |
|---|---|---|---|---|
| Ban đầu | — | 0 | 1 | [None] |
| Điều kiện 0+3>1 đúng, resize 2 | — | 0 | 2 | [None,None] |
| Ghi A tại chỉ số size=0 | 0 | 1 | 2 | [A,None] |
| Ghi B tại chỉ số size=1 | 1 | 2 | 2 | [A,B] |
| Ghi C tại chỉ số size=2 | 2 | 2 | 2 | IndexError; giữ [A,B] |

Bản sửa chọn dung lượng mới bằng cách gấp đôi số dung lượng cho đến khi đủ required_capacity, rồi mới gọi _resize đúng một lần. Ca trên chọn 1→2→4, sau khi ghi xong là [A,B,C,None], size=3. Lô 10 vào mảng 1 đơn chọn capacity=16, không phải 2.

### Chạy tay lỗi 2

Ca nhỏ nhất: mảng rỗng, index_of(X).

| Bước | j | _size | _capacity | _data | Kết quả |
|---|---|---|---|---|---|
| Ban đầu | — | 0 | 1 | [None] | Chưa tìm |
| range(0) không có phần tử | Không chạy | 0 | 1 | [None] | Bỏ qua vòng lặp |
| Cuối phương thức | — | 0 | 1 | [None] | Bản AI trả −1, sai yêu cầu |

Bản sửa thay nhánh cuối bằng `raise ValueError(...)`; không thay đổi dữ liệu khi tìm thất bại. Tìm thành công vẫn trả ngay chỉ số đầu tiên, không xét những ô None ngoài _size.

### Chạy tay lỗi 3

Ca nhỏ nhất: [X,X], size=2, capacity=2.

| Bước | j | _size | _capacity | _data | removed |
|---|---|---|---|---|---|
| Ban đầu | 0 | 2 | 2 | [X,X] | 0 |
| pop(0), dồn phần tử thứ hai | 0 | 1 | 2 | [X,None] | 1 |
| j tăng vô điều kiện | 1 | 1 | 2 | [X,None] | 1 |
| Điều kiện 1<1 sai | 1 | 1 | 2 | [X,None] | Trả 1, còn sót X |

Bản sửa chỉ tăng j ở nhánh không xóa. Sau pop đầu, j vẫn 0 nên xóa tiếp X còn lại, dữ liệu thành [None,None], size=0, trả 2. Mỗi vòng hoặc tăng j hoặc giảm size nên chắc chắn kết thúc.

## 3. Độ phức tạp thật của remove_all

Giả sử các vị trí ban đầu của m phần tử sẽ xóa là p0<p1<...<p(m−1). Sau t lần xóa trước đó, phần tử ở pt đang tại pt−t, mảng dài n−t. pop phải dịch `(n−t)−1−(pt−t)=n−1−pt` tham chiếu. Tổng:

```text
S = tổng (n−1−pt), t=0..m−1
S ≤ m(n−1) − m(m−1)/2
```

Vì vậy thời gian O(n+nm), xấu nhất Θ(n²), bộ nhớ phụ O(1). Nếu không có phần tử cần xóa thì chỉ dò n lần, O(n). Công thức áp dụng cho những phần tử thực sự được xóa; bản AI có lỗi liền nhau nên đôi khi còn không xóa đủ m mục tiêu.

Đo mảng xen kẽ [X,Y] lặp 20000 lần, n=40000, m=20000: pt=2t. Tổng dịch là `39999+39997+...+1 = 400000000`. Trường hợp xen kẽ này bản AI tình cờ không bỏ sót nên cả bản cũ và bản sửa đều xóa đủ 20000; hai phiên bản vẫn phải dịch cùng 400 triệu tham chiếu.

| Phiên bản | Thời gian 40000 đơn (giây) | Số xóa | moves do pop ghi nhận |
|---|---|---|---|
| Mã AI ban đầu | 65.757897 | 20000 | 400000000 |
| remove_all sửa đúng logic | 65.130419 | 20000 | 400000000 |
| remove_all_fast | 0.002971 | 20000 | 0 |

Máy đo: Python 3.15.0 (cùng phiên bản chọn trong VS Code), Windows 10, Intel Core i5-6300U @ 2.40 GHz; ngày 07/12/2026. Dùng time.perf_counter, tạo mảng bằng append trước khi bấm giờ; mỗi kết quả là một lần đo. moves là bộ đếm có sẵn chỉ tăng trong pop, không đếm mọi phép gán của bản nhanh. Bản nhanh vẫn ghi các phần tử sống và xóa tham chiếu đuôi; 0 moves không có nghĩa không làm việc.

## 4. Nhật ký giữ – sửa – loại bỏ

| Phần trong mã của AI | Quyết định (giữ / sửa / loại bỏ) | Lý do |
|---|---|---|
| Điều kiện mở rộng trong extend | Giữ ý tưởng | Phải kiểm tra size+len(values) có vượt capacity; giữ nguyên phép so sánh > |
| `self._resize(2 * self._capacity)` | Sửa | Tính new_capacity đủ chứa lô bằng gấp đôi nhiều lần, rồi resize một lần |
| `return -1` trong index_of | Loại bỏ, thay bằng ValueError | Tuân thủ đặc tả giống list.index |
| `j += 1` sau khi pop trong remove_all | Sửa | Chỉ tăng ở nhánh không xóa; sau pop xét lại phần tử vừa dồn vào j |
| Lời giải thích "duyệt một lượt nên O(n)" | Loại bỏ | Mỗi pop có vòng lặp dịch phần sau; tổng có thể bậc hai |

Giữ nguyên __init__, __len__, items, _resize, append và pop đã được đề xác nhận đúng. Giữ cả ba test AI; thêm test riêng vì ba test đó không phủ lô lớn, tìm thất bại và mã trùng liền nhau. extend không cần resize khi lô rỗng hoặc còn đủ chỗ. index_of vẫn O(n) thời gian, O(1) bộ nhớ; extend lô dài q có chi phí O(q) nếu không resize, O(n+q) khi cần cấp phát và sao chép.

## 5. Giải pháp thứ hai

Ý tưởng: dùng read_index đọc các ô hợp lệ từ 0 tới old_size−1 và write_index ghi phần tử khác value vào đầu mảng. Sau khi đọc hết, đặt các ô từ write_index tới old_size−1 về None, cập nhật _size=write_index, trả old_size−write_index. Không gọi pop, không resize; giữ thứ tự và đối tượng _data. Có một lượt xét phần tử và một đoạn xóa đuôi, tổng tối đa 2n lần xử lý ô, vẫn O(n).

Mã giả:

```text
old_size = size; write = 0
cho read từ 0 tới old_size−1:
    nếu data[read] khác value:
        data[write] = data[read]
        write += 1
cho j từ write tới old_size−1:
    data[j] = None
size = write
trả old_size−write
```

Bất biến: data[:write] là đúng dãy phần tử khác value đã đọc. write≤read, nên không ghi lên nguồn chưa đọc. Dọn đuôi giải phóng tham chiếu cũ và bảo đảm mọi ô ngoài size đều None; chỉ cập nhật size sau khi hoàn thành lượt đọc.

| Tiêu chí | remove_all (đã sửa) | remove_all_fast |
|---|---|---|
| Thời gian (Big-O) | O(n+nm), xấu nhất Θ(n²) | Θ(n), không phụ thuộc vị trí mục tiêu |
| Bộ nhớ phụ (Big-O) | O(1), ngoài mảng đã có | O(1), ngoài mảng đã có |
| Thời gian đo | 5 đơn: 0.0000151 giây; 40000: 65.130419 giây | 5 đơn: 0.0000140 giây; 40000: 0.002971 giây; 200000: 0.029347 giây |
| Dễ đọc | Ít dòng, cần chú ý nhánh tăng j | Hai chỉ số và bước dọn đuôi, dễ chứng minh bằng bất biến |
| Phù hợp với 5 đơn / 200.000 đơn | Đủ cho 5 đơn; dữ liệu lớn không phù hợp vì dịch lặp | Dùng được cả hai, phù hợp máy chủ 200000 đơn |

Giải pháp chọn và lý do: chọn remove_all_fast cho xử lý thực tế vì chi phí tuyến tính và không cần thêm mảng kết quả. Giữ remove_all dùng pop theo yêu cầu bài để chứng minh sửa đúng logic chưa đủ bảo đảm hiệu năng. Lượt đo 5 đơn có độ lớn gần chi phí đồng hồ, không dùng chênh lệch vài micro giây để kết luận; dữ liệu lớn và số tham chiếu dịch thể hiện rõ hơn.

Kiểm chứng sau sửa: `python -m pytest ss6/ex1 ss6/ex2 -q` đạt **31 passed**, gồm 7 test ex1, 3 test AI gốc ex2 và 21 test bổ sung ex2 trong test_don_ghep_bo_sung.py. Các test bổ sung phủ lô lớn, lô rỗng, tìm mã không có trong mảng rỗng/có dữ liệu, lần xuất hiện đầu, xóa liền nhau/ở cuối/toàn bộ/không có, giữ thứ tự, ô đuôi None, bản nhanh không gọi pop và dữ liệu 200000 đơn. Đoạn chạy thử don_ghep.py phải in đúng 3 dòng README.

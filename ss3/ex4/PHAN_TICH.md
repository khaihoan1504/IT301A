# Phân tích và thiết kế: bảng xếp hạng Liên Quân

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| 1. Top k | Chuỗi k, chuyển số nguyên dương | `<hạng>. <tên> - <điểm> điểm` | k sai: `Lỗi: Số người phải là số nguyên dương`; k>n lấy hết; rỗng không in dòng người chơi |
| 2. Điểm trận | Tên, điểm nguyên −100..100 (nhận `+25`) | `Zed99 có 2005 điểm, hạng 4/6.` | `Lỗi: Không có người chơi <tên>`; `Lỗi: Điểm trận phải là số nguyên từ -100 đến 100` |
| 3. Tra hạng | Tên bỏ khoảng trắng, không phân biệt hoa thường | `Hạng của KiraVN: 2/6 (2350 điểm).` | `Không có người chơi <tên>` |
| 4. Đo | n=500,1000,2000; tìm người cuối danh sách | Bảng ms/lần và tỉ lệ so với dòng trước | Dữ liệu đo riêng, không đổi bảng đang dùng |
| 5. Thoát | Chuỗi `5` | `Đã khóa bảng xếp hạng. GG!` | Thoát vòng lặp |

Menu chính sai: `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.` Hàm cập nhật tìm người trước, kiểm tra điểm sau, cuối cùng mới sửa điểm; lỗi giữ nguyên bảng. Điểm mới = max(0, điểm cũ + điểm trận), ví dụ 40−100 thành 0. Tên hiển thị dùng tên gốc đã lưu; lỗi không tìm thấy dùng tên nhập sau khi bỏ khoảng trắng.

Luồng: tạo bản sao dữ liệu mẫu → lặp menu → đọc chuỗi lựa chọn → chọn 1 hỏi k/in top; chọn 2 hỏi đủ tên và điểm, gọi apply_match, bắt ValueError hoặc tra hạng mới; chọn 3 tìm người/in hạng; chọn 4 đo; chọn 5 in lời chào và break. Sau các thao tác khác quay lại menu. EOF/Ctrl+C kết thúc gọn; nghiệp vụ không gọi input/print.

## 2. Phân tích bản cũ

| Hàm | Việc làm | Số bước theo n | Big-O |
|---|---|---|---|
| top_slow | Sao chép pool, lặp chọn điểm cao nhất, pop khỏi pool và append kết quả | Với t=min(k,n), k≥0: sao chép n, so sánh tổng t(2n−t−1)/2; pop dịch tối đa O(n) mỗi lượt | O(n+nt), k≥n là Θ(n²); bộ nhớ O(n+t) |
| rank_slow | Dựng toàn bộ top n rồi duyệt tìm tên | n(n−1)/2 so sánh điểm, dịch phần tử khi pop, thêm tối đa n bước tra tên | Θ(n²), kể cả tên không có; bộ nhớ O(n) |

Tra một hạng vẫn phải chờ dựng cả bảng vì `rank_slow` gọi `top_slow(players, len(players))` trước khi tìm. Bản cũ chỉ thay vị trí best khi gặp điểm lớn hơn (`>`), nên khi bằng điểm lấy người đứng trước trong pool. Việc pop giữ thứ tự tương đối người còn lại.

## 3. Thiết kế bản mới; bằng điểm

`top_fast`: trả list rỗng khi k≤0, còn lại dùng `sorted(players, key=điểm, reverse=True)[:k]`. sorted tạo list mới và ổn định, nên người bằng điểm giữ thứ tự đăng ký; chỉ dùng điểm làm khóa, không thêm tên vào khóa.

`rank_fast`: tìm người và ghi vị trí i cùng điểm s; không tìm thấy trả None. Sau đó duyệt đúng một lượt đếm người có điểm>s hoặc điểm=s và vị trí<i. Hạng bằng số đếm + 1, không cần sắp xếp.

```text
top_fast:
    nếu k<=0: trả []
    trả k phần tử đầu của bản sao sắp điểm giảm dần, ổn định
rank_fast:
    tìm vị trí i và điểm s của tên đã chuẩn hóa; không có -> None
    rank = 1
    cho mỗi người ở vị trí j:
        nếu điểm>s hoặc (điểm=s và j<i): rank += 1
    trả rank
```

Minh họa: ShadowFox tại vị trí 0, KiraVN tại vị trí 2 đều 2350 điểm. ShadowFox không có người trước nên hạng 1; KiraVN có ShadowFox bằng điểm đăng ký trước nên hạng 2. Bông và Zed99 cùng 1980 thì Bông trước. Sau Zed99 +25, điểm 2005 vượt Bông nên lên hạng 4. Các hàm tra/top chỉ đọc danh sách; chỉ apply_match sửa điểm người chơi khi hợp lệ.

## 4. Big-O và số đo

| Hàm | Thời gian | Bộ nhớ phụ, gồm kết quả |
|---|---|---|
| top_slow | O(n+n·min(k,n)), k≥n: Θ(n²) | O(n+min(k,n)) |
| top_fast | O(n log n) xấu nhất, gần tuyến tính khi có thứ tự; k≤0: O(1) | O(n+min(k,n)) |
| rank_slow | Θ(n²) | O(n) |
| rank_fast | O(n), tối đa hai lượt duyệt | O(1) |

Giả sử so sánh điểm và xử lý tên ngắn là O(1). find_player và apply_match đều O(n); top_fast([],k) trả [], rank_fast([],tên) trả None. Kiểm tra 200.000 người của cả top và rank đã đạt dưới 2 giây.

Phiên bản Python, máy đo: Python 3.12.10, Windows 10 build 19044, Intel Core i5-6300U @ 2.40 GHz; ngày 02/12/2026. `benchmark((500,1000,2000))`, `number=1`, dùng cùng danh sách và tra tên người cuối; dữ liệu tạo ngoài lúc đo.

| n | Bản cũ (ms) | Bản mới (ms) |
|---|---|---|
| 500 | 37.683 | 0.379 |
| 1.000 | 122.879 (x3.26) | 0.903 (x2.38) |
| 2.000 | 598.923 (x4.87) | 1.808 (x2.00) |

Chọn rank_fast cho tra hạng sau mỗi trận: chỉ đếm người đứng trước, tránh dựng toàn bảng. Số đo một lần dao động theo tải máy; xu hướng phù hợp cải thiện từ bậc hai sang tuyến tính.

## Nghiên cứu mở rộng

Phần này có hỗ trợ AI; đã kiểm chứng bằng `python nghien_cuu.py`. Dùng random.Random(10) để tái lập dữ liệu. Với 200.000 số 0..199999: xáo trộn ngẫu nhiên; tăng dần; giảm dần; tăng dần nhưng chọn đúng 2000 vị trí khác nhau rồi đổi chỗ từng cặp (1000 lần đổi). Tạo dữ liệu trước đo, lấy min của 5 nhóm, mỗi nhóm 3 lần sorted; chia 3 và đổi ra ms/lần.

| Dữ liệu 200.000 số | Thời gian sorted (ms) |
|---|---|
| Ngẫu nhiên | 108.536 |
| Đã xếp | 5.953 |
| Xếp ngược | 5.711 |
| Đã xếp, đảo 1% | 13.055 |

Tính ổn định: các phần tử có khóa bằng nhau giữ thứ tự ban đầu, kể cả khi reverse=True. Vì vậy top_fast sắp theo điểm vẫn giữ người đăng ký trước. Ví dụ thử: đầu vào `[ShadowFox:2350, Bông:1980, KiraVN:2350, Zed99:1980]` cho đầu ra `[ShadowFox:2350, KiraVN:2350, Bông:1980, Zed99:1980]`; script có assert xác nhận. [Sorting HOWTO](https://docs.python.org/3.12/howto/sorting.html#sort-stability-and-complex-sorts).

Timsort là sắp xếp trộn ổn định, thích nghi, khai thác các đoạn đã có thứ tự (run). Dãy giảm có thể được đảo thành run tăng; ít run thì ít việc trộn hơn. Xấu nhất O(n log n), dữ liệu đã có thứ tự có thể O(n). CPython 3.12 dùng chiến lược Powersort để chọn thứ tự trộn trong thiết kế này. [Thiết kế listsort của CPython](https://github.com/python/cpython/blob/3.12/Objects/listsort.txt).

Trong phép thử, dãy đã xếp và xếp ngược nhanh hơn dãy ngẫu nhiên; dãy đảo 1% vẫn giữ nhiều đoạn có thứ tự nên cũng nhanh hơn ngẫu nhiên. Đây là diễn giải kết quả đo, không cam kết mọi dữ liệu gần xếp đều có cùng tốc độ.

Nguồn đã đọc:

1. [Python 3.12 Sorting HOWTO — ổn định, reverse, Timsort](https://docs.python.org/3.12/howto/sorting.html).
2. [CPython 3.12 Objects/listsort.txt — thuật toán, run và Powersort](https://github.com/python/cpython/blob/3.12/Objects/listsort.txt).

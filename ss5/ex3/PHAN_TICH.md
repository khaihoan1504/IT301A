# Phân tích và thiết kế: tách chuỗi tìm kiếm Điện Máy Xanh

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| 1. Tách tìm kiếm | Chuỗi, bỏ khoảng trắng và đổi chữ thường bằng normalize | `Có <k> cách tách. Gợi ý: <từ> <từ> ...` | Không tách được: `Không tách được: có đoạn chưa có trong từ điển.` |
| 2. Thêm từ | Chuỗi, strip và chữ thường, dài 2–20 ký tự a-z, chưa có | `Đã thêm <từ>. Từ điển có <n> từ.` | Sai: `Lỗi: Từ khóa phải gồm 2 đến 20 chữ cái a-z`; trùng: `Lỗi: Từ khóa <từ> đã có` |
| 3. Xem từ điển | Không nhập thêm | Các từ xếp chữ cái, ngăn bằng dấu phẩy | sorted tạo bản sao, không đổi thứ tự từ điển đang lưu |
| 4. Đo | Chuỗi sacduphong lặp 6,8,10 lần, từ điển mẫu | Bảng ms/lần của count_slow và count_fast | Từ điển đo riêng, không ảnh hưởng từ vừa thêm |
| 5. Thoát | Chuỗi `5` | `Đã lưu từ điển. Tạm biệt!` | Dừng vòng lặp |

Chuỗi rỗng hoặc chứa ký tự ngoài a-z sau chuẩn hóa: `Lỗi: Chuỗi chỉ được gồm chữ cái a-z không dấu`. Menu sai: `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.` Chỉ append từ khóa sau khi mọi kiểm tra thành công; lỗi giữ nguyên từ điển.

Luồng: khởi tạo make_keywords → lặp menu → chọn 1 normalize, đếm và gợi ý; chọn 2 thêm, bắt lỗi; chọn 3 sorted và in; chọn 4 benchmark; chọn 5 in lời chào và break. Bắt ValueError để in `Lỗi: ...` rồi tiếp tục; EOF/Ctrl+C kết thúc gọn. Nghiệp vụ không input/print. Giữ nguyên make_keywords, normalize, count_slow và show_menu.

Hàm count_fast nhận text đã chuẩn hóa và list từ khóa không rỗng từng từ, trả số nguyên; best_split trả list ít từ nhất hoặc None. Nội bộ chuỗi rỗng có một cách tách (dãy từ rỗng), nên count_fast("",keywords)=1 và best_split("",keywords)=[]. Menu từ chối chuỗi rỗng bằng normalize theo đề. Chuỗi không ghép được có số cách 0 và gợi ý None.

## 2. Phân tích count_slow

Cây lời gọi count_slow("sacduphong", ...):

```text
C("sacduphong")
├── dùng "sac" → C("duphong")
│   ├── dùng "du" → C("phong")
│   │   └── dùng "phong" → C("") = 1
│   └── dùng "duphong" → C("") = 1
└── dùng "sacduphong" → C("") = 1
```

Một khối có 3 cách, nhưng 6 lời gọi kể cả gốc và 3 lần gọi cơ sở. Ba đường đều gặp cùng hậu tố rỗng; khi còn nhiều khối, chúng gặp lại cùng chuỗi khối phía sau. Không có cache nên mỗi lần lại dựng toàn bộ cây đằng sau.

Đặt A(k) là số lời gọi cho k khối. Khi k≥1, ba trạng thái đầu là khối đầy đủ, hậu tố bắt đầu duphong, hậu tố bắt đầu phong; sau đó có 3 nhánh cùng bài toán k−1 khối. Do đó A(0)=1, A(k)=3+3A(k−1), suy ra A(k)=(5·3^k−3)/2.

| Số lần lặp k | Số lời gọi bản cũ |
|---|---|
| 1 | 6 |
| 2 | 21 |
| 3 | 66 |
| k | (5·3^k−3)/2 |

Đã đếm độc lập bằng biến đếm sự kiện call của sys.setprofile với k=1,2,3, khớp công thức. Số cách tách là 3^k, khác với số lời gọi. Số lời gọi Θ(3^k); theo mô hình thao tác chuỗi O(1), thời gian Θ(m·3^k), với m=18 cố định là Θ(3^k). Trong Python còn có chi phí so từ và cắt hậu tố. Stack theo chiều dài chuỗi là O(n); các hậu tố được cắt trên đường gọi có thể chiếm tổng O(n²) ký tự.

## 3. Thiết kế count_fast, best_split và số đo

### count_fast: bảng số cách theo vị trí

Không cắt chuỗi đệ quy. counts[i] là số cách tách hậu tố bắt đầu ở i; counts[n]=1. Duyệt i từ n−1 về 0, thử từng word; nếu text.startswith(word,i) thì cộng counts[i+len(word)]. Mỗi vị trí được hoàn thành đúng một lần, các vị trí phía sau đã sẵn có.

```text
counts=[0]*(n+1); counts[n]=1
cho i từ n−1 về 0:
    cho word trong keywords:
        nếu word khớp tại i: counts[i] += counts[i+len(word)]
trả counts[0]
```

Không thay đổi từ điển, không gọi bản cũ, không tăng giới hạn đệ quy. Hàm dùng bảng mới ở mỗi lần gọi, nên thêm từ khóa rồi tính lại sẽ không dùng kết quả cũ.

### best_split: ít từ nhất và xử lý hòa

lengths[i] là số từ ít nhất để tách từ vị trí i, None nếu không thể; first_words[i] là từ đầu của cách tốt nhất. lengths[n]=0; duyệt ngược các vị trí, thử từ khớp có hậu tố tách được, xét 1+lengths[i+len(word)]. Ưu tiên số từ ít hơn; nếu bằng nhau, lấy word nhỏ hơn theo chữ cái. Sau đó bắt đầu ở vị trí 0, lần theo first_words để dựng list kết quả.

Quy tắc hòa đúng vì hai list có từ đầu khác nhau được quyết định ngay bằng so hai từ đó. Nếu từ đầu giống nhau, cả hai đi tới cùng một vị trí tiếp theo, nơi đã giữ hậu tố tối ưu. Vì vậy không cần tạo rồi so toàn bộ list ứng viên mỗi lần. Với abab, cách [a,bab] thắng [ab,ab] và [aba,b] vì đều dài 2 nhưng a nhỏ nhất.

Ví dụ: tainghebluetooth có 4 cách, gợi ý [tainghe,bluetooth]; sacduphongkhongday có 6 cách, gợi ý [sacduphong,khongday]; maytinhbang ban đầu không tách được. Sau khi thêm bang có 2 cách, gợi ý [maytinh,bang]. Chuỗi sacduphong lặp 30 lần cho 3^30=205891132094649 cách và gợi ý 30 từ sacduphong.

### Độ phức tạp

n là chiều dài chuỗi, m là số từ, L là độ dài từ lớn nhất. startswith và so hai từ khi hòa tốn O(L) xấu nhất. Cả count_fast và best_split có thời gian O(nmL), với L≤20 của từ điển ứng dụng thì O(nm). Dựng gợi ý thêm tối đa O(n) bước; mỗi hàm dùng O(n) ô bảng, stack O(1), kết quả gợi ý tối đa O(n) từ. Các cận này coi phép cộng số cách là O(1); số nguyên rất lớn còn có chi phí theo số bit. Không lưu list gợi ý đầy đủ tại mọi vị trí nên tránh bộ nhớ O(n²) cho các list hậu tố.

Phiên bản Python, máy đo: Python 3.12.10, Windows 10 build 19044, Intel Core i5-6300U @ 2.40 GHz. Đo ngày 06/12/2026 bằng `benchmark((6,8,10))`, number=1. Cùng từ điển mẫu, tạo chuỗi ngoài thời gian đo, timeit đo giây rồi quy đổi ms/lần. Hai hàm không giữ cache giữa lượt gọi.

| Số lần lặp | Bản cũ (ms) | Bản mới (ms) |
|---|---|---|
| 6 | 5.170 | 0.3005 |
| 8 | 33.774 | 0.2071 |
| 10 | 324.341 | 0.4529 |

Số đo một lượt dao động theo tải máy nên bản mới không nhất thiết tăng đều giữa hai kích thước gần nhau. Bộ kiểm tra đạt 8/8; đếm và gợi ý cho 300 ký tự đều đạt giới hạn 1 giây. Đã đối chiếu thêm số cách và gợi ý với liệt kê đầy đủ trên 100 chuỗi a/b ngẫu nhiên ngắn, gồm chuỗi rỗng và nhiều cách bằng số từ.

## Nghiên cứu mở rộng

lru_cache: cache_info, maxsize, hashable (phần nghiên cứu có hỗ trợ AI và đã chạy tự kiểm chứng):

- cache_info() trả hits (lấy lại kết quả), misses (phải thực thi hàm), maxsize và currsize. maxsize=None không giới hạn số mục; maxsize=2 giữ tối đa 2 mục, loại mục ít được dùng gần đây khi đầy. Cache giữ tham số và kết quả cho tới khi bị loại hoặc cache_clear(). Giới hạn số mục không phải giới hạn số byte. [Tài liệu functools](https://docs.python.org/3.12/library/functools.html#functools.lru_cache).
- Khóa cache dùng dict nên các tham số phải hashable: giá trị băm ổn định và phép so bằng nhất quán với hàm băm. List thay đổi được nên không dùng làm khóa; tuple chứa các chuỗi là hashable. Tuple chứa list vẫn không hợp lệ. [Python Glossary — hashable](https://docs.python.org/3.12/glossary.html#term-hashable).

Kết quả `python nghien_cuu.py`: truyền list từ khóa vào hàm được trang trí gây `TypeError: unhashable type: 'list'`; đổi sang tuple thì trả 59049 cách cho 10 khối. Mỗi cấu hình tạo một hàm/cache riêng; thời gian là min của 3 lượt timeit với cache được xóa trước từng lượt, kể cả thời gian cache_clear rất nhỏ. Thống kê bảng lấy từ một lần chạy riêng bắt đầu cache rỗng.

| maxsize | Kết quả | hits | misses | currsize | Thời gian (ms) |
|---|---|---|---|---|---|
| None | 59049 | 20 | 31 | 31 | 0.103 |
| 2 | 59049 | 20 | 31 | 2 | 0.109 |

Trên thứ tự từ điển và chuỗi này, cache 2 mục vẫn giữ được các hậu tố vừa cần dùng lại, nên không tăng misses. Hai cấu hình đều chỉ thực thi 31 trạng thái thay vì 147621 lời gọi của count_slow khi k=10. Thời gian chênh nhỏ không đủ kết luận chung rằng cache 2 mục luôn nhanh hay chậm; bộ nhớ và mức tái sử dụng phụ thuộc dữ liệu/thứ tự duyệt. Cache chứa chuỗi hậu tố ở đây có thể giữ tổng O(n²) ký tự với cấu hình không giới hạn; dùng vị trí nguyên làm khóa trong một closure là lựa chọn giảm sao chép. Mã chính chọn bảng theo vị trí để tránh cả stack đệ quy.

Nguồn đã đọc:

1. [Python 3.12 — functools.lru_cache, cache_info và cache_clear](https://docs.python.org/3.12/library/functools.html#functools.lru_cache).
2. [Python 3.12 — Glossary: hashable](https://docs.python.org/3.12/glossary.html#term-hashable).

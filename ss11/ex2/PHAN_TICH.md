# Phân tích và thiết kế: công thức khuyến mãi Haravan

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| 1. Xem giá | Shop với sản phẩm (mã,tên,giá gốc), formula hiện tại | `Công thức: ...`; từng dòng `<mã> \| <tên> \| <giá gốc> -> <giá mới>` | Chỉ đọc; promo_prices trả list tuple 4 phần tử, không sửa giá gốc |
| 2. Đổi công thức | Chuỗi công thức hậu tố, có biến gia, số nguyên không âm và + − * / | `Đã áp dụng: <công thức chuẩn hóa>`; bỏ khoảng trắng thừa | Lỗi cú pháp/chia 0 hoặc giá sản phẩm âm: báo `Lỗi: ...` và giữ công thức cũ |
| 3. Thử công thức | Menu phụ 1/2, chuỗi công thức và giá gốc chuyển thành int | `Kết quả: <giá>`; chỉ thử, không thay công thức Shop | Menu phụ sai: `Lựa chọn không hợp lệ.`; giá không chuyển được thành số nguyên dùng lỗi chung `Biểu thức không hợp lệ` |
| 4. Đo | n=1000,2000,4000 toán tử; công thức gia nối n lần ` 1 +`, giá thử 100 | Bảng ms/lần cho hai giải pháp | Dữ liệu đo riêng, không đổi công thức đang áp dụng |
| 5. Thoát | Chuỗi `5` | `Đã lưu công thức. Tạm biệt!` | Dừng vòng lặp |

Menu chính sai: `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.` Hai lỗi tính toán là `Biểu thức không hợp lệ` và `Không chia được cho 0`, tại menu có tiền tố `Lỗi: `. Đổi công thức ra âm báo `Giá sau khuyến mãi của <mã> bị âm`, chỉ ra sản phẩm đầu tiên gặp giá âm theo thứ tự products.

Không tự đặt thêm khoảng giá cho chức năng thử ngoài việc chuyển thành số nguyên. Quy tắc không âm của số viết trong công thức do to_tokens kiểm tra: `-5` viết liền là phần lạ, nhưng số âm sinh ra từ phép trừ vẫn được tính tiếp. Chỉ khi lưu công thức áp dụng cho sản phẩm mới bắt buộc giá cuối không âm. Các hàm to_tokens, apply, Shop, money và show_menu có sẵn được giữ nguyên; nghiệp vụ không input/print.

## 2. Luồng chương trình

1. Tạo Shop với 3 sản phẩm và công thức gia; lặp menu, đọc lựa chọn dạng chuỗi.
2. Chọn 1 gọi promo_prices dùng eval_v2 cho từng giá gốc và in. Chọn 2 chuẩn hóa khoảng trắng, tính thử bằng eval_v2 theo thứ tự mọi sản phẩm; chỉ gán shop.formula sau khi tất cả đều thành công và không âm.
3. Chọn 3 kiểm tra menu phụ trước khi hỏi công thức/giá, chuyển giá sang int rồi gọi hàm đã chọn. Giá không phải số nguyên được đổi sang lỗi chung INVALID; kết quả thử không làm thay đổi trạng thái Shop.
4. Chọn 4 đo hai hàm trên dữ liệu riêng; chọn 5 in lời chào rồi break. ValueError được bắt để báo lỗi và lặp tiếp; EOF/Ctrl+C kết thúc gọn.

Ví dụ giữ trạng thái: sau khi lưu gia 90 * 100 /, giá là 225000,432000,108000. Đổi sang gia 200000 - bị âm ở SP03 (−80000) nên công thức vẫn là gia 90 * 100 /. Công thức chứa %, thiếu số hoặc chia 0 cũng không được lưu. Giá gốc và danh sách sản phẩm luôn giữ nguyên.

## 3. Hai giải pháp

### Giải pháp 1

Ý tưởng: dùng to_tokens thay gia bằng price và kiểm tra từ vựng trước. Sau đó tìm toán tử đầu tiên từ trái sang phải, tính hai số ngay trước nó bằng apply, ghép kết quả vào vị trí ba token vừa xử lý. Lặp lại đến khi còn một số; thiếu hai toán hạng, còn nhiều số mà không có toán tử, hoặc một toán tử đứng riêng đều không hợp lệ.

Chạy tay `gia 3 + 2 * 1 - 4 /` với gia=1000:

| Bước | Toán tử đầu tiên | List token sau khi rút gọn |
|---|---|---|
| Tách ban đầu | — | [1000,3,+,2,*,1,−,4,/] |
| 1 | + | [1003,2,*,1,−,4,/] |
| 2 | * | [2006,1,−,4,/] |
| 3 | − | [2005,4,/] |
| 4 | / | [501] |

```text
tokens=to_tokens(text,price)
khi len(tokens)>1:
    duyệt tìm toán tử đầu tiên ở chỉ số i
    nếu i<2 hoặc hai phần trước không phải số: báo INVALID
    result=apply(op,tokens[i−2],tokens[i−1])
    tokens=tokens[:i−2] + [result] + tokens[i+1:]
    nếu không có toán tử mà còn nhiều phần: báo INVALID
cuối cùng phải có đúng một số; trả số đó
```

Với T token và p toán tử của công thức hợp lệ, T=2p+1. Mỗi bước rút gọn giảm list đi 2 phần tử nhưng phải duyệt/ghép lại. Chỉ tính các list kết quả sau từng phép ghép, số tham chiếu ghi là (T−2)+(T−4)+...+1=p²; các lát cắt và phép nối trung gian còn sao chép thêm. Việc tìm toán tử cũng có thể phải duyệt nhiều phần qua nhiều vòng. Do đó thời gian xấu nhất Θ(T²), bộ nhớ đồng thời O(T), dù tổng lượng cấp phát/chép qua mọi vòng là bậc hai.

Với ví dụ 9 token, các list kết quả dài 7,5,3,1, đã có 16 vị trí kết quả được ghi thay vì chỉ đọc mỗi token một lượt. Với chuỗi đo gia rồi cộng 1 liên tiếp, toán tử đầu luôn gần đầu list nên tìm không quá lâu, nhưng phần đuôi còn dài vẫn bị sao chép lại, đủ gây chi phí bậc hai.

### Giải pháp 2

Ý tưởng: sau cùng bước to_tokens, dùng stack và chỉ duyệt các token một lần trong pha tính. Gặp int thì append; gặp toán tử thì phải có hai số, lấy phải trước, trái sau rồi append apply(op,trái,phải). Kết thúc chỉ chấp nhận stack còn đúng một số, không ghép lại list công thức.

| Token | Stack sau token (đáy bên trái, đỉnh bên phải) |
|---|---|
| gia → 1000 | [1000] |
| 3 | [1000,3] |
| + | [1003] |
| 2 | [1003,2] |
| * | [2006] |
| 1 | [2006,1] |
| − | [2005] |
| 4 | [2005,4] |
| / | [501] |

```text
tokens=to_tokens(text,price); stack=[]
cho token trong tokens:
    nếu token là int: append token
    ngược lại:
        nếu stack có dưới 2 số: báo INVALID
        right=pop(); left=pop()
        append apply(token,left,right)
nếu stack không còn đúng 1 số: báo INVALID
trả pop()
```

Mỗi toán tử tính đúng một lần; với p toán tử, có p+1 số đầu vào, 2p+1 lần push và 2p+1 lần pop tính cả pop kết quả cuối. Tổng O(T) thao tác stack, bộ nhớ O(T) cho tokens và stack; không dùng đệ quy. Các cận này tính theo mô hình số nguyên có kích thước nhỏ, còn phép nhân/chia số lớn có chi phí theo số bit.

### Cùng kết quả và cùng lỗi

Cả hai dùng nguyên to_tokens và apply nên nhận cùng cú pháp, thay biến gia giống nhau và dùng chia nguyên //, không đổi thứ tự toán hạng. to_tokens kiểm tra toàn bộ từ vựng trước pha tính; chỉ sau đó xét thiếu toán hạng và chia 0 theo thứ tự toán tử trái sang phải. Chẳng hạn `1 0 / +` gặp phép chia 0 trước khi tới dấu + thiếu số; `1 + 0 /` thiếu số ngay tại + nên báo INVALID trước.

Nếu có phần lạ như % hoặc −5 viết liền, cả hai bị từ chối trong to_tokens; nếu còn thừa số khi hết phép tính thì INVALID. Một token gia hoặc một số riêng lẻ hợp lệ. `5 3 -` trả 2, `10 3 /` trả 3; các giá trị trung gian âm vẫn là int và được apply xử lý đúng.

## 4. So sánh

| Tiêu chí | Giải pháp 1 | Giải pháp 2 |
|---|---|---|
| Tốc độ (Big-O, số đo) | Θ(T²), n=4000 toán tử: 152.923 ms | Θ(T), n=4000 toán tử: 3.960 ms |
| Bộ nhớ phụ | O(T) đồng thời; nhiều list tạm và chép lặp | O(T), list token và stack, không ghép lại biểu thức |
| Độ dễ đọc | Gần cách rút gọn biểu thức bằng tay | Ngắn, cần hiểu thứ tự pop phải rồi trái |
| Dễ bảo trì | Phải quản lý vị trí toán tử, hai số trước và các lát cắt | Dựa vào bất biến stack, dùng chung apply và to_tokens |
| Phù hợp công thức dài | Dùng đối chứng/công thức ngắn | Chọn cho tính hàng loạt và công thức dài |

Phiên bản Python, máy đo: Python 3.15.0, Windows 10 build 19044, Intel Core i5-6300U @ 2.40 GHz; ngày 14/12/2026. Chạy `benchmark((1000,2000,4000))`, mỗi cột là một lượt timeit rồi đổi sang ms. Công thức được tạo trước khi bấm giờ, nhưng tách token và tính đều nằm trong hàm cần đo. n ở bảng là số toán tử, tổng token T=2n+1, giá gốc thử 100.

| n | Giải pháp 1 (ms) | Giải pháp 2 (ms) |
|---|---|---|
| 1.000 | 9.4652 | 0.8251 |
| 2.000 | 33.9674 | 4.1711 |
| 4.000 | 152.9227 | 3.9599 |

Lựa chọn và lý do: chọn eval_v2 cho set_formula, promo_prices và xử lý công thức dài vì tránh ghép lại list sau từng toán tử. Kết quả đo một lượt có nhiễu, đặc biệt thời gian nhỏ của bản stack không nhất thiết tăng đều; phân tích thao tác và kiểm thử dài là bằng chứng bổ sung, không chỉ nhìn một tỉ lệ thời gian.

Đo riêng eval_v2 trên `gia` + 100000 lần ` 1 +` (200001 token), giá gốc 5, trả 100005 trong 0.083704 giây, không tính thời gian tạo chuỗi. Bộ kiểm tra xác nhận dưới 1 giây. set_formula với P sản phẩm có thời gian O(P·T), chỉ cập nhật formula sau cùng; promo_prices cũng O(P·T) và tạo P tuple kết quả, không đổi sản phẩm gốc.

Đã chạy kiem_tra.py, đạt **7/7 mục**, gồm các kết quả/lỗi mẫu của cả hai bản, 300 công thức ngẫu nhiên so cả giá trị lẫn thông báo lỗi, công thức dài, giữ công thức cũ khi lỗi và chuỗi thao tác CLI. Cả hai bài ss11 đạt tổng 12/12 mục kiểm tra gốc; README, bộ kiểm tra và các phần Có sẵn được giữ nguyên.

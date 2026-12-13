# Phân tích và thiết kế: công thức giá hậu tố

## 1. Input / Output

| Hàm | Đầu vào (kiểu dữ liệu) | Trả về khi hợp lệ | Lỗi / trả về trong các bẫy |
|---|---|---|---|
| `evaluate` | formula: chuỗi token cách nhau bởi khoảng trắng; số nguyên có thể có dấu − dính liền; toán tử +,−,*,/ | Số nguyên là kết quả hậu tố; phép / dùng chia nguyên làm tròn xuống | ValueError với đúng một trong các thông báo rỗng, thiếu số, thừa số, chia 0, ký hiệu lạ |
| `price_message` | Cùng chuỗi formula | `Giá: <tiền có dấu chấm>đ`, ví dụ `Giá: 225.000đ` | Bắt ValueError của evaluate và trả `Lỗi công thức: <thông báo>`, không làm chương trình dừng |

Ví dụ một số đứng riêng là công thức hợp lệ: `99000` trả 99000. Giá âm vẫn là kết quả hợp lệ theo đề: `5000 8000 -` trả −3000, hiển thị `Giá: -3.000đ`. Dấu − đứng riêng là toán tử, không phải số; −2 là một token số âm. Khoảng trắng đầu/cuối hoặc nhiều khoảng trắng được loại bằng split(). Giữ nguyên money và đoạn chạy thử có sẵn.

Thuật toán: tokens=formula.split(); rỗng thì báo lỗi. Duyệt trái sang phải; số hợp lệ được append vào stack. Với toán tử một ký tự thuộc OPS, kiểm tra đủ hai số, pop phải rồi pop trái, tính và append kết quả. Hết token phải còn đúng một giá trị, pop để trả về. Không eval, không đệ quy, không chuyển số nguyên qua float.

## 2. Chạy tay 500000 500000 10 * 100 / -

| Phần tử | Ngăn xếp sau phần tử |
|---|---|
| Bắt đầu | [] |
| 500000 | [500000] |
| 500000 | [500000,500000] |
| 10 | [500000,500000,10] |
| * | [500000,5000000] |
| 100 | [500000,5000000,100] |
| / | [500000,50000] |
| − | [450000] |

Kết thúc còn đúng một số 450000, price_message trả `Giá: 450.000đ`. Stack viết từ đáy bên trái tới đỉnh bên phải.

## 3. Vị trí phát hiện từng loại lỗi

| Lỗi | Vị trí kiểm tra | Ví dụ và thông báo |
|---|---|---|
| Rỗng | Ngay sau split, trước khi duyệt | `"   "` → `Công thức rỗng` |
| Thiếu số | Gặp toán tử, kiểm tra len(stack)<2 trước mọi pop | `120000 * 2` → `Thiếu số cho phép tính *`; `+` → `Thiếu số cho phép tính +` |
| Thừa số | Sau khi xử lý hết token, len(stack) phải bằng 1 | `120000 2 3 *` → `Thừa số, công thức chưa hoàn chỉnh` |
| Chia 0 | Sau khi lấy hai số, trước khi tính phép / | `100000 0 /` → `Chia cho 0` |
| Ký hiệu lạ | Token không phải toán tử đơn và không phải chuỗi chữ số có thể có một dấu − đầu | `12a`, `1.5`, `^`, `x` → `Ký hiệu không hợp lệ: <token>` |

Kiểm tra theo thứ tự đọc, dừng ở lỗi đầu tiên; lỗi thừa số chỉ xét sau khi đọc hết. Phải kiểm tra cả độ dài token khi dùng OPS: token `*/` hay `+-` không phải một toán tử hợp lệ dù là đoạn con của chuỗi OPS. Chuyển số bằng int có bắt ValueError để thông báo vẫn theo đặc tả.

## 4. Thứ tự hai số

Trong hậu tố `<trái> <phải> <toán tử>`, số phải được push sau nên ở đỉnh stack và bị pop trước. Do đó phải gán right=stack.pop() rồi left=stack.pop(), sau đó tính left−right hoặc left//right. Nếu nhầm thứ tự: `10 3 -` thành −7 thay vì 7; `10 3 /` thành 0 thay vì 3. Với cộng/nhân nhầm thứ tự có thể không lộ lỗi vì hai phép này giao hoán.

Phép chia dùng `//`, đúng làm tròn xuống cả với số âm: `-7 3 /` là −3, không phải −2. Dùng int(left/right) vừa làm tròn khác cho số âm, vừa đưa số nguyên lớn qua float và có thể mất chính xác.

Chuyển `(120000 - 15000) * 2` sang hậu tố: **`120000 15000 - 2 *`**. Trừ trước được 105000, nhân 2 được 210000. Chạy evaluate cho kết quả 210000 và price_message trả `Giá: 210.000đ`; ca này có trong test bổ sung.

## 5. Bộ dữ liệu thử

| Công thức | Kết quả mong đợi | Kết quả chạy thật |
|---|---|---|
| `10 3 -` | 7 | 7, `Giá: 7đ` |
| `10 3 /` | 3 | 3, `Giá: 3đ` |
| `3 10 -` | −7 | −7, `Giá: -7đ` |
| `   7   -2   * ` | −14 | −14, `Giá: -14đ` |
| `120000 * 2` | Thiếu số ở toán tử * | `Lỗi công thức: Thiếu số cho phép tính *` |
| `120000 2 3 *` | Hết công thức còn hai số | `Lỗi công thức: Thừa số, công thức chưa hoàn chỉnh` |
| `100000 0 /` | Không được chia 0 | `Lỗi công thức: Chia cho 0` |
| `120000 2 x` | Ký hiệu x không hợp lệ | `Lỗi công thức: Ký hiệu không hợp lệ: x` |
| `12a`, `1.5`, `^` (mỗi token thử riêng) | Không phải số/toán tử hợp lệ | Đúng thông báo `Ký hiệu không hợp lệ: ...` cho từng token |
| Chuỗi rỗng | Công thức rỗng | `Lỗi công thức: Công thức rỗng` |
| `5000 8000 -` | −3000 | `Giá: -3.000đ` |
| `120000 15000 - 2 *` | 210000 | `Giá: 210.000đ` |
| `-7 3 /` | −3, làm tròn xuống | `Giá: -3đ` |
| `1 ` nối với `1 + ` lặp 50000 lần | 100001 token, tổng 50001 | evaluate trả 50001, không đệ quy |

Các kỳ vọng tính trước khi chạy, kết quả thật được kiểm tra ngày 14/12/2026 bằng Python 3.15.0. Cả 8 test gốc và 8 test bổ sung ex1 đều đạt. Test bổ sung còn phủ chia với mẫu số âm, số nguyên lớn hơn giới hạn biểu diễn chính xác liên tiếp của float và token toán tử ghép không hợp lệ. Chạy cong_thuc_gia.py khớp đủ 9 dòng của README.

## 6. Độ phức tạp

Gọi n là số token. Trong mô hình mỗi token số và phép toán số nguyên có kích thước nhỏ, mỗi token được xét một lần, mỗi số trung gian chỉ push/pop hữu hạn lần; append/pop cuối list có chi phí khấu hao O(1), nên evaluate tốn O(n) thời gian, O(n) bộ nhớ phụ cho tokens và stack.

Độ cao stack xấu nhất là n nếu nhận n số liên tiếp rồi mới phát hiện thừa số. Với công thức hợp lệ có m số và m−1 toán tử nhị phân, n=2m−1; đưa toàn bộ m số lên trước rồi mới tính có độ cao m=(n+1)/2. Công thức dài trong test lại chỉ cần stack cao tối đa 2, vì cứ thêm một số rồi cộng ngay.

Nếu xét tổng chiều dài văn bản L và độ lớn số nguyên, split cần O(L) thời gian/bộ nhớ; int và phép nhân/chia có chi phí theo số chữ số/số bit, nên không coi O(n) ở trên là cận độc lập với độ lớn số. price_message có cùng chi phí evaluate, thêm định dạng chuỗi theo số chữ số kết quả.

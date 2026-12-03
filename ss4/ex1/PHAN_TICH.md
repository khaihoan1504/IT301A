# Phân tích và thiết kế: mã xác thực theo bộ đếm

## 1. Input / Output

| Hàm | Đầu vào (kiểu dữ liệu) | Trả về khi hợp lệ | Trả về trong các bẫy |
|---|---|---|---|
| `otp_value_v1(seed, counter, mod)` | Ba số nguyên; counter ≥ 0, mod ≥ 1 | Số nguyên là phần dư của seed mũ counter chia mod, thuộc [0,mod−1] | counter=0: 1%mod; mod=1: 0; seed lớn: giảm seed theo mod trước khi nhân |
| `otp_value_v2(seed, counter, mod)` | Cùng hợp đồng với v1 | Cùng số nguyên như v1, dùng đệ quy chia đôi | Các bẫy như v1; counter tới 1 tỷ chỉ cần tối đa 31 lời gọi đồng thời |
| `otp_message(seed, counter, mod)` | Ba số nguyên; mod hợp lệ trong [1,1000000] | Chuỗi `Mã xác thực lần <counter>: <mã 6 chữ số>` | counter<0: `Bộ đếm không hợp lệ.`; mod ngoài giới hạn: `Cấu hình thiết bị không hợp lệ.` |

Các hàm tính nhận dữ liệu thỏa tiền điều kiện trong docstring; kiểm tra dữ liệu đầu vào thuộc trách nhiệm `otp_message`. Hàm thông báo kiểm tra counter trước, rồi mod; không tính phần dư với mod=0. Với mod≤1000000, phần dư lớn nhất là 999999 nên định dạng `:06d` luôn đủ đúng 6 chữ số.

Ví dụ và các bẫy:

| seed, counter, mod | Giá trị tính / thông báo |
|---|---|
| 7, 3, 1000000 | 343 / `Mã xác thực lần 3: 000343` |
| 123457, 0, 999983 | 1 / `Mã xác thực lần 0: 000001` |
| 5, 0, 1 hoặc 5, 4, 1 | 0; hiển thị mã `000000` |
| 1999998, 2, 999983 | Seed rút về 32, kết quả 1024 |
| 123457, −1, 999983 | `Bộ đếm không hợp lệ.` |
| 123457, 5, 0 hoặc 1000001 | `Cấu hình thiết bị không hợp lệ.` |
| 123457, 5000, 999983 | `Mã xác thực lần 5000: 492548` |
| 123457, 1000000000, 999983 | `Mã xác thực lần 1000000000: 450434` |

## 2. Giải pháp 1

Ý tưởng: nhân lặp từ kết quả ban đầu 1%mod, đúng counter lần. Mỗi lần chỉ giữ phần dư của tích và giảm seed theo mod từ đầu, tránh tạo số lũy thừa rất lớn. Thuật toán dùng vòng lặp nên không gặp lỗi đệ quy sâu, nhưng không phù hợp bộ đếm 1 tỷ vì cần 1 tỷ phép nhân.

Minh họa trên ví dụ ở mục 1: seed=7, counter=3, mod=1000000. Kết quả đi qua `1 → 7 → 49 → 343`; định dạng thành `000343`.

Mã giả:

```text
result = 1 % mod
base = seed % mod
lặp counter lần:
    result = (result * base) % mod
trả result
```

Bất biến: sau i vòng, result là phần dư của seed mũ i. Ban đầu i=0 đúng; mỗi vòng nhân thêm một seed nên vẫn đúng; kết thúc i=counter thu được giá trị cần tính.

Không dùng đệ quy: thay giảm bộ đếm bằng lời gọi lồng nhau bằng vòng lặp, tiết kiệm call stack. Chỉ có 1 frame hàm tính, không phụ thuộc counter; không cần tăng giới hạn đệ quy. Mỗi bước dùng một phép nhân và một phép chia lấy dư, ngoài bước chuẩn hóa ban đầu.

## 3. Giải pháp 2

Ý tưởng: chia đôi số mũ bằng một lời gọi đệ quy, rồi bình phương phần dư vừa tính. Nếu số mũ lẻ thì nhân thêm seed; dùng lại kết quả nửa số mũ nên không tạo hai nhánh giống nhau. Mỗi lần bộ đếm giảm khoảng một nửa, vì vậy số bước chỉ tăng theo logarit.

Minh họa trên ví dụ ở mục 1: lời gọi đi xuống `3 → 1 → 0`; khi quay lên, mũ 0 trả 1, mũ 1 bình phương 1 và nhân 7 được 7, mũ 3 bình phương 7 và nhân 7 được 343. Tất cả phép nhân đều lấy dư theo 1000000.

Mã giả:

```text
value(seed, counter, mod):
    nếu counter == 0: trả 1 % mod
    half = value(seed, counter // 2, mod)
    result = (half * half) % mod
    nếu counter lẻ: result = (result * (seed % mod)) % mod
    trả result
```

Tính đúng: nếu counter=2q thì kết quả là bình phương giá trị mũ q; nếu counter=2q+1 thì nhân thêm seed. Lấy dư sau mỗi phép nhân không làm đổi phần dư cuối cùng.

Ba câu hỏi kiểm tra đệ quy:

1. Trường hợp cơ sở là gì? counter=0, trả `1 % mod`, xử lý đúng cả mod=1.
2. Có tiến về cơ sở không? Với counter>0, `counter // 2` luôn nhỏ hơn counter và không âm, cuối cùng bằng 0.
3. Kết hợp và trả kết quả lời gọi nhỏ thế nào? Lưu giá trị half, bình phương, nhân seed nếu lẻ, lấy dư rồi `return result`; không quên return và không gọi lại cùng bài toán con.

Độ sâu đồng thời của riêng otp_value_v2 là 1 khi counter=0; với counter>0 là floor(log2(counter))+2, tính cả frame cơ sở. Với counter≤1 tỷ, tối đa 31 frame; otp_message gọi bên ngoài thêm 1 frame. Không cần thay sys.setrecursionlimit.

## 4. Đo thời gian và số lời gọi

| Kích thước | Giải pháp 1 (giây) | Giải pháp 2 (giây) | Số lời gọi GP1 | Số lời gọi GP2 |
|---|---|---|---|---|
| 100 | 0.000017782 | 0.000003305 | 1 | 8 |
| 200 | 0.000036276 | 0.000002791 | 1 | 9 |
| 400 | 0.000066393 | 0.000002832 | 1 | 10 |
| 800 | 0.000141009 | 0.000006884 | 1 | 11 |
| 1000000 | Không đo | 0.000012203 | Không đo | 21 |
| 1000000000 | Không đo | 0.000031070 | Không đo | 31 |

Phiên bản Python và máy đo: Python 3.12.10, Windows 10 build 19044, Intel Core i5-6300U @ 2.40 GHz. Đo ngày 03/12/2026, seed=123457, mod=999983. Mỗi số là min của 5 nhóm `timeit.repeat`, mỗi nhóm 1000 lần, chia 1000 để được giây/lần; không bật đếm lời gọi khi đo thời gian.

Đếm bằng biến `calls` ngoài hàm và `sys.setprofile`: khi sự kiện là `call` và `frame.f_code` là code của hàm đang đo thì tăng calls. Chạy một lần riêng, rồi khôi phục profiler cũ. GP1 không đệ quy nên có 1 lời gọi, nhưng có counter vòng lặp; GP2 có số lời gọi đúng bằng độ sâu vì chỉ có một nhánh. Chỉ đo GP1 tới 800 như đề yêu cầu, không chờ tính tuyến tính với 1 tỷ.

Cách tái lập phép đo và đếm (chạy từ thư mục ex1):

```python
import sys
import timeit
from ma_xac_thuc import otp_value_v1, otp_value_v2

def count_calls(function, counter):
    calls = 0
    def profile(frame, event, arg):
        nonlocal calls
        if event == "call" and frame.f_code is function.__code__:
            calls += 1
    previous = sys.getprofile()
    try:
        sys.setprofile(profile)
        function(123457, counter, 999983)
    finally:
        sys.setprofile(previous)
    return calls

for counter in (100, 200, 400, 800, 10**6, 10**9):
    for function in (otp_value_v1, otp_value_v2):
        if function is otp_value_v1 and counter > 800:
            continue
        samples = timeit.repeat(
            lambda: function(123457, counter, 999983), repeat=5, number=1000)
        print(counter, function.__name__, min(samples) / 1000,
              count_calls(function, counter))
```

Các phép mũ trong đoạn điều khiển đo chỉ tạo kích thước thử, không nằm trong hai hàm tính. Số đo có nhiễu tải máy nên không nhất thiết tăng đều ở mỗi dòng; đối chiếu cả Big-O và số lời gọi.

## 5. So sánh

| Tiêu chí | Giải pháp 1 | Giải pháp 2 |
|---|---|---|
| Thời gian (Big-O) | O(c+1), c=counter | O(1+log2(c+1)) |
| Bộ nhớ phụ, kể cả call stack (Big-O) | O(1), một frame | O(1+log2(c+1)), tối đa 31 frame với c≤1 tỷ |
| Kết quả đo | c=800: 0.000141009 giây/lần | c=800: 0.000006884; c=1 tỷ: 0.000031070 giây/lần |
| Dễ đọc, dễ bảo trì | Ngắn, dễ chứng minh bằng số lần nhân | Cần hiểu mũ chẵn/lẻ, cơ sở và return; tránh tính half hai lần |
| Phù hợp với bối cảnh | Tốt cho bộ đếm nhỏ, không đủ nhanh cho 1 tỷ | Đủ nhanh cho bộ đếm lớn, không đệ quy sâu tuyến tính |

Giải pháp được chọn và lý do: otp_message dùng GP2 vì chỉ cần 31 lời gọi với bộ đếm 1 tỷ thay cho 1 tỷ vòng nhân. Bộ kiểm tra xác nhận hai lần tính 5000 và 1 tỷ dưới 2 giây, không RecursionError. Với mod≤1000000, sau chuẩn hóa mọi toán hạng nhân nhỏ hơn mod, tích trước khi lấy dư nhỏ hơn mod·mod. Big-O trên coi phép toán số nguyên trong giới hạn này là O(1).

## 6. Chạy tay

| Lời gọi / vòng | Giải pháp 1 | Giải pháp 2 |
|---|---|---|
| Khởi đầu | seed=3, mod=1000, result=1 | Gọi counter=13 |
| 1 | counter đã xử lý 1: result=3 | Đi xuống 13→6 |
| 2 | 2: result=9 | Đi xuống 6→3 |
| 3 | 3: result=27 | Đi xuống 3→1 |
| 4 | 4: result=81 | Đi xuống 1→0; cơ sở trả 1 |
| 5 | 5: result=243 | Quay lên counter=1: 1×1%1000=1; 1×3%1000=3, trả 3 |
| 6 | 6: result=729 | Quay lên counter=3: 3×3=9; 9×3=27, trả 27 |
| 7 | 7: result=187 | Quay lên counter=6: 27×27%1000=729, trả 729 |
| 8 | 8: result=561 | Quay lên counter=13: 729×729%1000=441; 441×3%1000=323, trả 323 |
| 9 | 9: result=683 | Đã kết thúc |
| 10 | 10: result=49 | — |
| 11 | 11: result=147 | — |
| 12 | 12: result=441 | — |
| 13 | 13: result=323, trả 323 | — |

Tổng số phép nhân: giải pháp 1 **13**, giải pháp 2 **7** (4 lần bình phương, 3 lần nhân thêm seed tại counter 1, 3, 13). Không tính phép lấy dư là phép nhân. Bảng đặt hai tiến trình cạnh nhau để theo dõi, không có nghĩa mỗi hàng mất cùng thời gian.

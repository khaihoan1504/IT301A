# Phân tích và thiết kế tra bưu gửi VNPost

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| 1. Xem kho | Chọn `1` | Mỗi dòng là `<vị trí>. <số hiệu>`, vị trí bắt đầu từ 0, số hiệu tăng dần | Kho rỗng có 0 dòng bưu gửi |
| 2. Nhận bưu gửi | Chuỗi số hiệu | `Đã nhận <số hiệu> ở vị trí <i>`, cập nhật cả list và set | Bỏ khoảng trắng hai đầu và đổi sang chữ hoa. Dạng sai báo `Lỗi: Số hiệu phải có dạng EE, 9 chữ số, VN`. Mã trùng báo `Lỗi: Số hiệu đã có: <số hiệu>`. Có thể chèn ở đầu hoặc cuối |
| 3. Phát xong | Chuỗi số hiệu | Xóa mã khỏi cả hai cấu trúc và in `Đã phát <số hiệu>` | Mã sai dạng báo lỗi định dạng. Mã vắng báo `Lỗi: Không có số hiệu: <số hiệu>`, kể cả khi vị trí chèn bằng độ dài list |
| 4. Kiểm tra hàng loạt | Chuỗi mã ngăn bằng dấu phẩy hoặc khoảng trắng | `Có <k>/<n> số hiệu trong kho`, nếu thiếu thêm dòng `Không có: <các mã>` | Chuỗi chỉ có dấu phân cách báo `Lỗi: Chưa nhập số hiệu nào`. Một mã sai làm cả lô báo lỗi định dạng. Mã lặp được tính theo số lần nhập, thứ tự trong từng list kết quả giữ theo đầu vào |
| 5. Đo | Chọn `5`, dùng 100.000, 200.000, 400.000 mã và 20.000 lượt tra | Bảng thời gian list nhị phân, set và kích thước hai cấu trúc | Hai cách dùng cùng các mã cần tra. Tạo kho và dữ liệu tra trước khi tính giờ |
| 6. Thoát | Chọn `6` | `Kho còn <n> bưu gửi. Tạm biệt!` | Lựa chọn khác menu in `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 6.` |

## 2. Luồng chương trình

1. Tạo `Tracker` từ dữ liệu mẫu. Chuẩn hóa các số hiệu, đưa vào set để loại bản trùng rồi xếp các phần tử của set thành list. Nhờ đó `codes == sorted(code_set)` ngay sau khi tạo kho, kể cả nguồn có nhiều cách viết của cùng số hiệu.
2. Lặp menu. Xem kho bằng cách duyệt list đã xếp.
3. Khi nhận, kiểm tra mã, tìm vị trí chèn, từ chối nếu đã có rồi mới cập nhật list và set. Khi phát xong, kiểm tra mã có thật trong kho trước khi xóa ở cả hai nơi.
4. Khi kiểm tra hàng loạt, tách các mã và xác thực toàn bộ trước, rồi gọi `has_list` cho từng mã để chia vào list có và list thiếu. Chức năng này chỉ đọc dữ liệu.
5. Khi đo, dựng các kho riêng với hạt giống 20 và dùng chung từng bộ truy vấn cho hai cách. Menu bắt `ValueError` để in lỗi rồi nhận lệnh tiếp theo. Chọn `6` thì kết thúc.

## 3. has_list và deliver: giải thuật, chạy tay

`has_list` thực hiện các bước sau.

1. Chuẩn hóa và kiểm tra dạng số hiệu.
2. Lấy `i = bisect_left(codes, code)`, tức vị trí đầu tiên có giá trị lớn hơn hoặc bằng code, hoặc bằng n nếu code lớn hơn mọi phần tử.
3. Trả `i < n and codes[i] == code`. Điều kiện độ dài được xét trước, nên mã lớn hơn mọi phần tử và kho rỗng đều an toàn.

`deliver` thực hiện các bước sau.

1. Chuẩn hóa số hiệu và lấy vị trí i bằng `bisect_left`.
2. Nếu i bằng n hoặc phần tử ở i khác mã cần tìm, báo `Không có số hiệu: <mã>`.
3. Nếu có, xóa phần tử ở i bằng `pop`, xóa cùng số hiệu khỏi set, rồi trả mã đã phát.

Mỗi dòng dưới đây bắt đầu từ kho mẫu có 8 mã.

| Số hiệu | Vị trí bisect | Kết quả has_list | Kết quả deliver |
|---|---:|---|---|
| EE100200301VN | 0 | `0 < 8` và phần tử trùng mã, trả `True` | Bỏ mã đầu khỏi cả hai cấu trúc, còn 7 mã |
| EE999999999VN | 8 | `8 < 8` sai, trả `False` | Báo `Không có số hiệu: EE999999999VN`, hai cấu trúc giữ nguyên |
| EE100200400VN | 4 | Phần tử ở 4 là EE100200410VN, trả `False` | Báo mã vắng. Nếu gọi add với mã này thì chèn đúng vào vị trí 4 |

Vị trí bisect biểu thị chỗ phù hợp để chèn, nên vẫn phải kiểm tra phần tử bằng mã. Các phép kiểm tra lỗi hoàn tất trước khi nhận hoặc phát, giúp tránh cập nhật một cấu trúc rồi mới phát hiện dữ liệu sai.

## 4. Số đo và Big-O

Đo trên CPython 3.15.2 64-bit, Windows 11 Pro, AMD Ryzen 5 7500F. Kho được tạo từ mẫu ngẫu nhiên không trùng trong khoảng 0 đến 999.999.999, dùng `random.Random(20)`. Mỗi kích thước dùng 20.000 mã tra ngẫu nhiên trong cùng khoảng, đa số vắng mặt. Cả hai hàm tra đều có bước kiểm tra và chuẩn hóa số hiệu, nên thời gian này được tính ở cả hai cách.

Mỗi cách đo ba lượt bằng `timeit.repeat`, mỗi lượt gọi hết bộ truy vấn một lần và lấy thời gian nhỏ nhất. Thời gian cũng gồm bước tạo list kết quả bool giống nhau ở hai phép đo. KB được tính bằng số byte chia 1.024.

| n | List nhị phân (ms) | Set (ms) | List (KB) | Set (KB) |
|---:|---:|---:|---:|---:|
| 100.000 | 9,9676 | 3,9102 | 781,3047 | 4.096,2109 |
| 200.000 | 10,7777 | 4,2349 | 1.562,5547 | 8.192,2109 |
| 400.000 | 13,7428 | 3,9682 | 3.125,0547 | 16.384,2109 |

`sys.getsizeof` chỉ đo chính list hoặc set, gồm vùng chứa tham chiếu và phần quản lý. Hai cấu trúc cùng tham chiếu các chuỗi mã, nên bảng trên chưa cộng bộ nhớ nội dung chuỗi.

| Thao tác | List đã xếp | Set |
|---|---|---|
| Tra | O(log n) do bisect | O(1) trung bình, O(n) xấu nhất khi va chạm băm hàng loạt |
| Nhận | O(log n) để xác định vị trí, O(n) xấu nhất để dịch phần tử | O(1) trung bình khấu hao, một lượt có thể O(n) khi mở rộng hoặc va chạm |
| Phát xong | O(log n) để tìm, O(n) xấu nhất để dịch phần còn lại | O(1) trung bình, O(n) xấu nhất |

Trong `Tracker`, nhận và phát đều cập nhật cả hai cấu trúc nên có chi phí O(n) xấu nhất theo phần list. Giữ hai cấu trúc cần O(n) bộ nhớ, với hằng số thực tế thể hiện ở bảng đo. Kiểm tra một lô q mã mất O(q log n) và O(q) bộ nhớ cho các list kết quả, khi xem độ dài mã là cố định.

Bộ kiểm tra đạt 4/4 mục, gồm 60.000 lượt tra trên 300.000 mã dưới 2 giây, các vị trí đầu cuối, lỗi nhập và kịch bản menu. Kiểm tra bổ sung xác nhận nguồn có mã viết thường hoặc lặp vẫn tạo kho chuẩn, và lệnh lỗi giữ hai cấu trúc khớp nhau.

## 5. Chọn list hay set

List xếp sẵn phù hợp khi cần in theo thứ tự thường xuyên, tìm mã kế tiếp hoặc tiết kiệm bộ nhớ vùng chứa. Sau khi có vị trí bisect, có thể lấy số hiệu kế tiếp theo thứ tự. Bộ nhớ vùng chứa list trong phép đo thấp hơn set rõ rệt.

Set phù hợp khi cần nhiều lần kiểm tra có hay không và thường xuyên nhận, phát bưu gửi. Với bưu cục chủ yếu thực hiện các thao tác này, có thể lấy set làm cấu trúc chính và xếp khi cần in báo cáo. Nếu cần tra theo vị trí và xuất thứ tự liên tục, list xếp sẵn vẫn hữu ích.

Bài làm giữ cả hai cấu trúc đúng yêu cầu để đo và đối chiếu. Việc chọn cấu trúc cho hệ thống thực tế cần dựa vào tần suất cập nhật, nhu cầu xem theo thứ tự và bộ nhớ khả dụng.

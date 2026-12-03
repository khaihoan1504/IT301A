"""Sinh mã xác thực theo bộ đếm cho thiết bị thanh toán MoMo tại cửa hàng (mô hình đơn giản hóa)."""


def otp_value_v1(seed, counter, mod):
    """Giá trị seed mũ counter rồi lấy phần dư khi chia cho mod (counter >= 0, mod >= 1)."""
    # Nhân lặp, giữ phần dư: O(counter) thời gian, O(1) bộ nhớ phụ.
    result = 1 % mod
    base = seed % mod
    for _ in range(counter):
        result = result * base % mod
    return result


def otp_value_v2(seed, counter, mod):
    """Cùng kết quả với otp_value_v1, cài theo giải pháp thứ hai."""
    # Chia đôi số mũ, chỉ gọi một nhánh: O(log(counter+1)) thời gian và stack.
    if counter == 0:
        return 1 % mod
    half = otp_value_v2(seed, counter // 2, mod)
    result = half * half % mod
    if counter % 2 == 1:
        result = result * (seed % mod) % mod
    return result


def otp_message(seed, counter, mod):
    """Mã hiển thị 6 chữ số trên thiết bị, dùng giải pháp đã chọn."""
    # Kiểm tra dữ liệu rồi dùng chia đôi số mũ: O(log(counter+1)) thời gian và stack.
    if counter < 0:
        return "Bộ đếm không hợp lệ."
    if not 1 <= mod <= 1000000:
        return "Cấu hình thiết bị không hợp lệ."
    value = otp_value_v2(seed, counter, mod)
    return f"Mã xác thực lần {counter}: {value:06d}"


if __name__ == "__main__":
    print(otp_message(7, 3, 1000000))
    print(otp_message(123457, 10, 999983))
    print(otp_message(123457, 0, 999983))
    print(otp_message(5, 4, 1))
    print(otp_message(123457, -1, 999983))
    print(otp_message(123457, 5000, 999983))
    print(otp_message(123457, 1000000000, 999983))

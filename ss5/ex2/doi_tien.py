"""Nghiệp vụ quầy đổi tiền mới dịp Tết của Vietcombank chi nhánh Hoàn Kiếm.

Khách đổi một số tiền (bội của 10.000đ, tối đa 3.000.000đ) sang tiền mới các mệnh giá trong DENOMS.
"Một cách đổi" là một bộ số tờ của từng mệnh giá (không quan tâm thứ tự đưa tờ).
"""
import timeit

DENOMS = [500000, 200000, 100000, 50000, 20000, 10000]
MAX_AMOUNT = 3000000


def money(amount):
    """Có sẵn. 1500000 -> "1.500.000đ"."""
    return f"{amount:,}".replace(",", ".") + "đ"


def parse_amount(text):
    """Có sẵn. Số tiền là số nguyên, bội của 10.000, từ 10.000 đến MAX_AMOUNT; sai báo ValueError."""
    text = text.strip()
    if not text.isdigit() or int(text) % 10000 or not 10000 <= int(text) <= MAX_AMOUNT:
        raise ValueError("Số tiền phải là bội của 10.000đ, từ 10.000đ đến 3.000.000đ")
    return int(text)


def count_ways_v1(amount, i=0):
    """Giải pháp 1. Số cách đổi amount bằng các mệnh giá DENOMS[i:]. Đệ quy."""
    # Chọn dùng thêm một tờ hiện tại hoặc bỏ hẳn mệnh giá đó.
    if amount == 0:
        return 1
    if amount < 0 or i >= len(DENOMS):
        return 0
    return count_ways_v1(amount - DENOMS[i], i) + count_ways_v1(amount, i + 1)


def count_ways_v2(amount, i=0):
    """Giải pháp 2: cùng kết quả với giải pháp 1, cách làm khác và nhanh hơn rõ rệt; 3.000.000đ trong 1 giây."""
    if amount < 0 or amount % 10000:
        return 0
    units = amount // 10000
    counts = [0] * (units + 1)
    counts[0] = 1
    # Mệnh giá ở vòng ngoài: chỉ đếm tổ hợp, không đếm thứ tự đưa tờ.
    for denomination in DENOMS[i:]:
        note_units = denomination // 10000
        for total in range(note_units, units + 1):
            counts[total] += counts[total - note_units]
    return counts[units]


def fewest_notes(amount, i=0):
    """Phương án ít tờ nhất: list bộ (mệnh giá, số tờ) theo mệnh giá giảm dần, bỏ mệnh giá 0 tờ.
    Lấy nhiều nhất có thể tờ mệnh giá lớn rồi đổi phần còn lại. Đệ quy trên các mệnh giá, không vòng lặp."""
    if amount == 0 or i >= len(DENOMS):
        return []
    denomination = DENOMS[i]
    count, remaining = divmod(amount, denomination)
    rest = fewest_notes(remaining, i + 1)
    if count:
        return [(denomination, count)] + rest
    return rest


def benchmark(amounts, number=1):
    """Với từng số tiền: đo bằng timeit một lần count_ways_v1 và một lần count_ways_v2 (xóa cache trước nếu có).
    Trả về list bộ (số tiền, ms giải pháp 1, ms giải pháp 2)."""
    rows = []
    for amount in amounts:
        ms_v1 = timeit.timeit(lambda: count_ways_v1(amount), number=number) * 1000 / number
        ms_v2 = timeit.timeit(lambda: count_ways_v2(amount), number=number) * 1000 / number
        rows.append((amount, ms_v1, ms_v2))
    return rows

"""Tìm k tài xế gần nhất cho một đơn giao hàng Ahamove: hai giải pháp cùng kết quả, đo so sánh."""
import random
import timeit


def make_drivers():
    """Có sẵn. Dữ liệu mẫu: list [mã tài xế, khoảng cách tới điểm lấy hàng (mét)]."""
    return [["AH201", 1800], ["AH202", 650], ["AH203", 3200], ["AH204", 650], ["AH205", 120], ["AH206", 940]]


def add_driver(drivers, code, distance_text):
    """Thêm tài xế đang rảnh; mã AH + 3 chữ số, không trùng; khoảng cách nguyên 0 đến 20000; trả mã."""
    code = code.strip().upper()
    digits = code[2:]
    if len(code) != 5 or not code.startswith("AH"):
        raise ValueError("Mã tài xế phải có dạng AH và 3 chữ số")
    if not (digits.isascii() and digits.isdigit()):
        raise ValueError("Mã tài xế phải có dạng AH và 3 chữ số")

    for driver in drivers:
        if driver[0] == code:
            raise ValueError(f"Tài xế đã có: {code}")

    error = "Khoảng cách phải là số nguyên từ 0 đến 20000"
    try:
        distance = int(distance_text)
    except ValueError:
        raise ValueError(error) from None
    if not 0 <= distance <= 20000:
        raise ValueError(error)

    drivers.append([code, distance])
    return code


def check_k(drivers, k_text):
    """Có sẵn. k là số nguyên từ 1 đến min(10, số tài xế); trả k."""
    m = min(10, len(drivers))
    t = k_text.strip()
    if not t.isdigit() or not 1 <= int(t) <= m:
        raise ValueError("Số tài xế phải từ 1 đến %d" % m)
    return int(t)


def _driver_key(driver):
    return (driver[1], driver[0])


def nearest_v1(drivers, k_text):
    """Giải pháp 1: k tài xế gần nhất [mã, mét], gần trước, cùng khoảng cách theo mã; không sửa drivers."""
    k = check_k(drivers, k_text)
    working = [driver[:] for driver in drivers]
    for index in range(1, len(working)):
        current = working[index]
        current_key = _driver_key(current)
        position = index - 1
        while position >= 0 and _driver_key(working[position]) > current_key:
            working[position + 1] = working[position]
            position -= 1
        working[position + 1] = current
    return working[:k]


def nearest_v2(drivers, k_text):
    """Giải pháp 2: cùng kết quả với giải pháp 1; không xếp cả danh sách."""
    k = check_k(drivers, k_text)
    working = [driver[:] for driver in drivers]
    for start in range(k):
        smallest = start
        for index in range(start + 1, len(working)):
            if _driver_key(working[index]) < _driver_key(working[smallest]):
                smallest = index
        working[start], working[smallest] = working[smallest], working[start]
    return working[:k]


def benchmark(sizes=(1000, 2000, 4000), k="5"):
    """Mỗi n một dòng (n, ms giải pháp 1, ms giải pháp 2) trên n tài xế ngẫu nhiên (hạt giống 8)."""
    rng = random.Random(8)
    rows = []
    for size in sizes:
        drivers = []
        for index in range(size):
            code = f"AH{index % 1000:03d}"
            distance = rng.randint(0, 20000)
            drivers.append([code, distance])

        v1_ms = min(timeit.repeat(
            lambda: nearest_v1(drivers, k), number=1, repeat=3
        )) * 1000
        v2_ms = min(timeit.repeat(
            lambda: nearest_v2(drivers, k), number=1, repeat=3
        )) * 1000
        rows.append((size, v1_ms, v2_ms))
    return rows

"""Tốc độ bốc dỡ nhỏ nhất ở cảng Gemadept: hai giải pháp cùng kết quả (thử lần lượt, tìm nhị phân trên đáp án), đo so sánh."""
import random
import timeit


def make_ships():
    """Có sẵn. Dữ liệu mẫu: các tàu chờ cập bến theo thứ tự, mỗi tàu là (mã tàu, số container)."""
    return [("GMD01", 340), ("GMD02", 125), ("GMD03", 610), ("GMD04", 90), ("GMD05", 455)]


def hours_needed(ships, speed):
    """Có sẵn. Tổng số giờ khi bốc dỡ speed container mỗi giờ: mỗi tàu cần ceil(container / speed) giờ, các tàu làm lần lượt."""
    return sum((count + speed - 1) // speed for _, count in ships)


def check_hours(text):
    """Có sẵn. Số giờ là số nguyên từ 1 đến 10000; trả int."""
    t = text.strip()
    if not t.isdigit() or not 1 <= int(t) <= 10000:
        raise ValueError("Số giờ phải là số nguyên từ 1 đến 10000")
    return int(t)


def check_feasible(ships, hours):
    """Báo lỗi khi không có tàu, hoặc khi số giờ ít hơn số tàu (mỗi tàu cần ít nhất 1 giờ)."""
    if not ships:
        raise ValueError("Chưa có tàu nào")
    if hours < len(ships):
        raise ValueError(f"Không thể xong {len(ships)} tàu trong {hours} giờ")


def min_speed_v1(ships, hours):
    """Giải pháp 1: thử speed = 1, 2, 3, ... đến khi kịp; trả (speed nhỏ nhất, số lần gọi hours_needed)."""
    check_feasible(ships, hours)
    speed = 1
    checks = 0
    while True:
        checks += 1
        if hours_needed(ships, speed) <= hours:
            return speed, checks
        speed += 1


def min_speed_v2(ships, hours):
    """Giải pháp 2: cùng kết quả; tìm nhị phân trên đoạn tốc độ [1, số container lớn nhất của một tàu].

    Tốc độ càng lớn thì số giờ càng ít (đơn điệu), nên tìm vị trí đầu tiên "kịp". Trả (speed, số lần gọi hours_needed).
    """
    check_feasible(ships, hours)
    low = 1
    high = max(count for _, count in ships)
    best = high
    checks = 0
    while low <= high:
        middle = (low + high) // 2
        checks += 1
        if hours_needed(ships, middle) <= hours:
            best = middle
            high = middle - 1
        else:
            low = middle + 1
    return best, checks


def choose(which):
    """Trả hàm của giải pháp which ("1" hoặc "2")."""
    which = which.strip()
    if which == "1":
        return min_speed_v1
    if which == "2":
        return min_speed_v2
    raise ValueError("Giải pháp phải là 1 hoặc 2")


def add_ship(ships, code, count_text):
    """Thêm tàu vào cuối hàng chờ: mã GMD + 2 chữ số không trùng, số container nguyên 1 đến 5000; trả mã."""
    code = code.strip().upper()
    digits = code[3:]
    if len(code) != 5 or not code.startswith("GMD"):
        raise ValueError("Mã tàu phải có dạng GMD và 2 chữ số")
    if not (digits.isascii() and digits.isdigit()):
        raise ValueError("Mã tàu phải có dạng GMD và 2 chữ số")
    if any(ship[0] == code for ship in ships):
        raise ValueError(f"Mã tàu đã có: {code}")

    error = "Số container phải là số nguyên từ 1 đến 5000"
    try:
        count = int(count_text)
    except ValueError:
        raise ValueError(error) from None
    if not 1 <= count <= 5000:
        raise ValueError(error)
    ships.append((code, count))
    return code


def fake_ships(rng, count):
    """Có sẵn. count tàu giả, mỗi tàu 1 đến 5000 container."""
    return [("T%05d" % k, rng.randint(1, 5000)) for k in range(count)]


def benchmark(sizes=(100, 200, 400)):
    """Mỗi n một dòng (n, ms giải pháp 1, ms giải pháp 2, lần kiểm tra 1, lần kiểm tra 2); số giờ = 3n; hạt giống 20."""
    rng = random.Random(20)
    rows = []
    for count in sizes:
        ships = fake_ships(rng, count)
        hours = 3 * count
        _, checks_v1 = min_speed_v1(ships, hours)
        _, checks_v2 = min_speed_v2(ships, hours)
        v1_ms = min(timeit.repeat(lambda: min_speed_v1(ships, hours), number=1, repeat=3)) * 1000
        v2_ms = min(timeit.repeat(lambda: min_speed_v2(ships, hours), number=1, repeat=3)) * 1000
        rows.append((count, v1_ms, v2_ms, checks_v1, checks_v2))
    return rows

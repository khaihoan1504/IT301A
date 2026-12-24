"""Hàng chờ pha chế của The Coffee House: xếp theo giờ đặt, phục vụ đơn sớm nhất, đo hai cách xếp."""
import sys
import timeit


def make_orders():
    """Có sẵn. Dữ liệu mẫu: list đơn (mã, giờ đặt HH:MM, món) theo thứ tự máy nhận đơn."""
    return [("CH101", "08:05", "Cà phê sữa đá"), ("CH102", "08:07", "Trà đào"), ("CH104", "08:06", "Bạc xỉu"),
            ("CH103", "08:07", "Latte"), ("CH105", "08:10", "Cold brew")]


def check_time(text):
    """Giờ HH:MM từ 07:00 đến 22:00; trả chuỗi đã bỏ khoảng trắng."""
    text = text.strip()
    error = "Giờ đặt phải có dạng HH:MM từ 07:00 đến 22:00"

    if len(text) != 5 or text[2] != ":":
        raise ValueError(error)

    digits = text[:2] + text[3:]
    if not (digits.isascii() and digits.isdigit()):
        raise ValueError(error)

    hours = int(text[:2])
    minutes = int(text[3:])
    total = hours * 60 + minutes
    if minutes >= 60 or not 7 * 60 <= total <= 22 * 60:
        raise ValueError(error)
    return text


def add_order(orders, code, time_text, drink):
    """Nhận đơn mới vào cuối; mã CH + 3 chữ số, không trùng; trả mã."""
    code = code.strip().upper()
    digits = code[2:]
    if len(code) != 5 or not code.startswith("CH"):
        raise ValueError("Mã đơn phải có dạng CH và 3 chữ số")
    if not (digits.isascii() and digits.isdigit()):
        raise ValueError("Mã đơn phải có dạng CH và 3 chữ số")

    for order in orders:
        if order[0] == code:
            raise ValueError(f"Mã đơn đã có: {code}")

    time_text = check_time(time_text)
    drink = drink.strip()
    if drink == "":
        raise ValueError("Tên món không được để trống")

    orders.append((code, time_text, drink))
    return code


def _order_key(order):
    """Khóa xếp của một đơn: giờ trước, cùng giờ thì so mã."""
    return (order[1], order[0])


def insertion_view(orders):
    """List MỚI theo giờ đặt tăng dần, cùng giờ theo mã; Insertion sort; không sửa orders."""
    working = list(orders)

    for index in range(1, len(working)):
        current = working[index]
        current_key = _order_key(current)
        position = index - 1

        while position >= 0 and _order_key(working[position]) > current_key:
            working[position + 1] = working[position]
            position -= 1

        working[position + 1] = current

    return working


def selection_view(orders):
    """Cùng kết quả với insertion_view nhưng bằng Selection sort (để đo so sánh)."""
    working = list(orders)
    for start in range(len(working) - 1):
        smallest = start
        for index in range(start + 1, len(working)):
            if _order_key(working[index]) < _order_key(working[smallest]):
                smallest = index

        working[start], working[smallest] = working[smallest], working[start]

    return working


def serve(orders):
    """Lấy ra đơn sớm nhất (theo insertion_view) khỏi hàng chờ; trả đơn đó."""
    if not orders:
        raise ValueError("Không có đơn chờ")
    first = insertion_view(orders)[0]
    orders.remove(first)
    return first


def bench(size):
    """(size, ms Insertion, ms Selection, số byte của list chép) trên hàng chờ gần xếp xong: đã xếp rồi chen 5 đơn muộn ở đầu."""
    orders = []
    for index in range(size):
        minutes = 7 * 60 + index // 1000
        time_text = f"{minutes // 60:02d}:{minutes % 60:02d}"
        code = f"CH{index % 1000:03d}"
        orders.append((code, time_text, "Món mẫu"))

    nearly_sorted = orders[-5:] + orders[:-5]

    insertion_ms = min(timeit.repeat(
        lambda: insertion_view(nearly_sorted), number=1, repeat=3
    )) * 1000
    selection_ms = min(timeit.repeat(
        lambda: selection_view(nearly_sorted), number=1, repeat=3
    )) * 1000

    copied_bytes = sys.getsizeof(list(nearly_sorted))
    return (size, insertion_ms, selection_ms, copied_bytes)

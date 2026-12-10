"""Nghiệp vụ hành trình nhiều chặng của Vietnam Airlines: đảo chiều hành trình để tạo chuyến về.

Hành trình là danh sách liên kết đơn có head (sân bay đi), tail (sân bay đến cuối). Mỗi node giữ mã sân bay 3 chữ cái.
Không dùng list Python để lưu hành trình.
"""
import timeit


class Node:
    def __init__(self, value, next=None):
        self.value = value
        self.next = next


class Route:
    """Danh sách liên kết đơn có head, tail."""

    def __init__(self):
        self.head = None
        self.tail = None

    def add_last(self, value):
        """Có sẵn. Thêm value sau tail."""
        node = Node(value)
        if self.head is None:
            self.head = node
        else:
            self.tail.next = node
        self.tail = node

    def to_text(self):
        """Có sẵn. Chuỗi dạng "HAN -> DAD -> None"."""
        parts, current = [], self.head
        while current is not None:
            parts.append(str(current.value))
            current = current.next
        return " -> ".join(parts + ["None"])


def make_route():
    """Có sẵn. Hành trình mẫu."""
    route = Route()
    for code in ["HAN", "DAD", "SGN", "PQC"]:
        route.add_last(code)
    return route


def make_big_route(n):
    """Có sẵn. Hành trình giả lập n điểm."""
    route = Route()
    for k in range(n):
        route.add_last(k)
    return route


def add_airport(route, text):
    """Thêm sân bay vào cuối: mã 3 chữ cái (viết hoa, bỏ khoảng trắng). Lỗi: "Mã sân bay phải gồm 3 chữ cái",
    "Sân bay trùng với điểm cuối hành trình". Trả về mã đã thêm."""
    code = text.strip().upper()
    if len(code) != 3 or not all("A" <= char <= "Z" for char in code):
        raise ValueError("Mã sân bay phải gồm 3 chữ cái")
    if route.tail is not None and route.tail.value == code:
        raise ValueError("Sân bay trùng với điểm cuối hành trình")
    route.add_last(code)
    return code


def reverse_v1(route):
    """Giải pháp 1. Đảo chiều hành trình ngay trên route: không tạo node mới, không dùng list; head, tail đúng sau khi đảo."""
    remaining_head = route.head
    reversed_head = None
    reversed_tail = None
    while remaining_head is not None:
        previous = None
        current = remaining_head
        # Tìm node cuối của phần còn lại: phải duyệt lại từ đầu mỗi lượt.
        while current.next is not None:
            previous = current
            current = current.next
        if previous is None:
            remaining_head = None
        else:
            previous.next = None
        if reversed_head is None:
            reversed_head = current
        else:
            reversed_tail.next = current
        reversed_tail = current
    route.head = reversed_head
    route.tail = reversed_tail


def reverse_v2(route):
    """Giải pháp 2: cùng kết quả, cách làm khác, nhanh hơn rõ rệt; 200.000 điểm trong 1 giây. Cùng các ràng buộc."""
    previous = None
    current = route.head
    route.tail = route.head
    while current is not None:
        # Giữ phần chưa xử lý trước khi đổi chiều next của node hiện tại.
        following = current.next
        current.next = previous
        previous = current
        current = following
    route.head = previous


def benchmark(sizes, number=1):
    """Với từng n: đo (ms) mỗi giải pháp trên một make_big_route(n) mới (thời gian tạo không tính). Trả về list bộ (n, ms 1, ms 2)."""
    rows = []
    for n in sizes:
        seconds_v1 = 0
        seconds_v2 = 0
        for _ in range(number):
            route_v1 = make_big_route(n)
            route_v2 = make_big_route(n)
            # Tạo cả hai hành trình ngoài timeit, mỗi lần đảo dùng dữ liệu mới.
            seconds_v1 += timeit.timeit(lambda: reverse_v1(route_v1), number=1)
            seconds_v2 += timeit.timeit(lambda: reverse_v2(route_v2), number=1)
        rows.append((n, seconds_v1 * 1000 / number, seconds_v2 * 1000 / number))
    return rows

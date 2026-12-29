"""Tra số hiệu bưu gửi EMS của Bưu điện Việt Nam (VNPost): list xếp sẵn + tìm kiếm nhị phân và set; đo thời gian, bộ nhớ."""
from bisect import bisect_left
import random
import sys
import timeit


def make_codes():
    """Có sẵn. Dữ liệu mẫu: các số hiệu đang lưu kho, đã xếp tăng dần."""
    return ["EE100200301VN", "EE100200315VN", "EE100200342VN", "EE100200388VN", "EE100200410VN",
            "EE100200457VN", "EE100200493VN", "EE100200520VN"]


def check_code(text):
    """Số hiệu dạng EE + 9 chữ số + VN (không phân biệt hoa thường); trả chuỗi viết hoa."""
    code = text.strip().upper()
    digits = code[2:-2]
    if len(code) != 13 or not code.startswith("EE") or not code.endswith("VN"):
        raise ValueError("Số hiệu phải có dạng EE, 9 chữ số, VN")
    if not (digits.isascii() and digits.isdigit()):
        raise ValueError("Số hiệu phải có dạng EE, 9 chữ số, VN")
    return code


class Tracker:
    """Kho bưu gửi: codes là list luôn xếp tăng dần, code_set là set cùng nội dung (hai cấu trúc luôn khớp)."""

    def __init__(self, codes=()):
        self.code_set = {check_code(code) for code in codes}
        self.codes = sorted(self.code_set)

    def has_list(self, code):
        """Có số hiệu trong list không: tìm vị trí bằng bisect rồi so một phần tử; không dùng in trên list."""
        code = check_code(code)
        position = bisect_left(self.codes, code)
        return position < len(self.codes) and self.codes[position] == code

    def has_set(self, code):
        """Có số hiệu trong set không."""
        return check_code(code) in self.code_set

    def add(self, text):
        """Nhận bưu gửi vào kho; trả (số hiệu, vị trí trong list)."""
        code = check_code(text)
        position = bisect_left(self.codes, code)
        if position < len(self.codes) and self.codes[position] == code:
            raise ValueError(f"Số hiệu đã có: {code}")
        self.codes.insert(position, code)
        self.code_set.add(code)
        return code, position

    def deliver(self, text):
        """Phát xong: bỏ số hiệu khỏi cả list và set; trả số hiệu."""
        code = check_code(text)
        position = bisect_left(self.codes, code)
        if position == len(self.codes) or self.codes[position] != code:
            raise ValueError(f"Không có số hiệu: {code}")
        self.codes.pop(position)
        self.code_set.remove(code)
        return code

    def batch(self, text):
        """Kiểm tra nhiều số hiệu (cách nhau bởi khoảng trắng hoặc dấu phẩy); trả (list có, list không có) theo thứ tự nhập."""
        entries = text.replace(",", " ").split()
        if not entries:
            raise ValueError("Chưa nhập số hiệu nào")
        codes = [check_code(entry) for entry in entries]
        found = []
        missing = []
        for code in codes:
            if self.has_list(code):
                found.append(code)
            else:
                missing.append(code)
        return found, missing


def benchmark(sizes=(100000, 200000, 400000), queries=20000):
    """Mỗi n một dòng (n, ms list nhị phân, ms set, KB list, KB set) cho cùng queries số hiệu ngẫu nhiên; hạt giống 20."""
    rng = random.Random(20)
    rows = []
    for count in sizes:
        tracker = Tracker(f"EE{value:09d}VN" for value in rng.sample(range(10 ** 9), count))
        targets = [f"EE{rng.randrange(10 ** 9):09d}VN" for _ in range(queries)]
        list_ms = min(timeit.repeat(
            lambda: [tracker.has_list(code) for code in targets], number=1, repeat=3
        )) * 1000
        set_ms = min(timeit.repeat(
            lambda: [tracker.has_set(code) for code in targets], number=1, repeat=3
        )) * 1000
        list_kb = sys.getsizeof(tracker.codes) / 1024
        set_kb = sys.getsizeof(tracker.code_set) / 1024
        rows.append((count, list_ms, set_ms, list_kb, set_kb))
    return rows

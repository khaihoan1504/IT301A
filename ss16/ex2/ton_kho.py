"""Sổ tồn kho theo mã SKU của Coolmate, hai giải pháp cùng giao diện."""
import re
import timeit


def _find_row(rows, sku):
    for row in rows:
        if row[0] == sku:
            return row
    return None


def _require_row(rows, sku):
    row = _find_row(rows, sku)
    if row is None:
        raise ValueError(f"Không có mã {sku}")
    return row


def _take_from_row(row, qty):
    if qty > row[1]:
        raise ValueError(f"Không đủ hàng {row[0]} (còn {row[1]})")
    row[1] -= qty
    return row[1]


class StockV1:
    """Giải pháp 1. Lỗi: "Không có mã <SKU>", "Không đủ hàng <SKU> (còn <k>)"."""

    def __init__(self):
        self._rows = []                        # list các cặp [sku, số lượng]

    def add(self, sku, qty):
        """Nhập kho qty cái; trả tồn mới."""
        sku = sku.upper()
        row = _find_row(self._rows, sku)
        if row is None:
            self._rows.append([sku, qty])
            return qty
        row[1] += qty
        return row[1]

    def take(self, sku, qty):
        """Xuất kho qty cái; trả tồn còn lại."""
        return _take_from_row(_require_row(self._rows, sku.upper()), qty)

    def qty(self, sku):
        """Tồn của mã; mã chưa từng nhập thì báo lỗi."""
        return _require_row(self._rows, sku.upper())[1]

    def size(self):
        """Số mã SKU khác nhau."""
        return len(self._rows)

    def pairs(self):
        """List (sku, tồn) theo thứ tự bất kỳ."""
        return [(sku, qty) for sku, qty in self._rows]


class StockV2:
    """Giải pháp 2: bảng băm chaining tự cài (không dùng dict, set), giữ hệ số tải không quá 0,75."""

    def __init__(self):
        self._capacity = 8
        self._buckets = [[] for _ in range(8)]
        self._size = 0

    def _index(self, sku):
        value = 0
        for char in sku:
            value = value * 31 + ord(char)
        return value % self._capacity

    def _resize(self):
        old_buckets = self._buckets
        self._capacity *= 2
        self._buckets = [[] for _ in range(self._capacity)]
        # Tính lại chỉ số vì hàm băm lấy dư theo số ô mới.
        for bucket in old_buckets:
            for row in bucket:
                self._buckets[self._index(row[0])].append(row)

    def add(self, sku, qty):
        """Nhập kho qty cái; trả tồn mới."""
        sku = sku.upper()
        bucket = self._buckets[self._index(sku)]
        row = _find_row(bucket, sku)
        if row is not None:
            row[1] += qty
            return row[1]

        bucket.append([sku, qty])
        self._size += 1
        if self._size * 4 > self._capacity * 3:
            self._resize()
        return qty

    def take(self, sku, qty):
        """Xuất kho qty cái; trả tồn còn lại."""
        sku = sku.upper()
        bucket = self._buckets[self._index(sku)]
        return _take_from_row(_require_row(bucket, sku), qty)

    def qty(self, sku):
        """Tồn của mã; mã chưa từng nhập thì báo lỗi."""
        sku = sku.upper()
        bucket = self._buckets[self._index(sku)]
        return _require_row(bucket, sku)[1]

    def size(self):
        """Số mã SKU khác nhau."""
        return self._size

    def pairs(self):
        """List (sku, tồn) theo thứ tự bất kỳ."""
        return [(sku, qty) for bucket in self._buckets for sku, qty in bucket]


class Store:
    """Có sẵn. Kho: sổ tồn đang dùng."""

    def __init__(self, stock):
        self.stock = stock


def make_store(cls=StockV1):
    """Có sẵn. Kho mẫu: 6 mã."""
    stock = cls()
    for sku, qty in (("AT-BASIC-M", 120), ("AT-BASIC-L", 80), ("QJ-SHORT-M", 45), ("TAT-COTTON", 300), ("AK-GIO-XL", 12), ("QL-JOG-L", 0)):
        stock.add(sku, qty)
    return Store(stock)


def parse(text):
    """(SKU in hoa, số lượng) từ "SKU xSỐ"; SKU 3 đến 15 ký tự chữ, số, gạch ngang; số lượng 1 đến 10000."""
    text = text.strip()
    match = re.fullmatch(r"([A-Za-z0-9-]{3,15})\s+x([0-9]+)", text)
    if match is not None:
        sku, digits = match.groups()
        digits = digits.lstrip("0")
        if 1 <= len(digits) <= 5:
            qty = int(digits)
            if qty <= 10000:
                return sku.upper(), qty
    raise ValueError(f"Dòng hàng sai dạng: {text}")


def switch(store, cls):
    """Đổi giải pháp, giữ nguyên mọi mã và tồn."""
    if type(store.stock) is cls:
        return
    new_stock = cls()
    for sku, qty in store.stock.pairs():
        new_stock.add(sku, qty)
    store.stock = new_stock


def workload(cls, n):
    """Có sẵn. Nhập n mã, rồi n lần xuất kho và n lần tra."""
    s = cls()
    for i in range(n):
        s.add("SKU%06d" % i, 5)
    for i in range(n):
        s.take("SKU%06d" % ((i * 7919) % n), 1)
        s.qty("SKU%06d" % ((i * 104729) % n))


def benchmark(sizes):
    """Mỗi n: (n, ms giải pháp 1, ms giải pháp 2) của workload."""
    rows = []
    for n in sizes:
        list_ms = timeit.timeit(lambda: workload(StockV1, n), number=1) * 1000
        table_ms = timeit.timeit(lambda: workload(StockV2, n), number=1) * 1000
        rows.append((n, list_ms, table_ms))
    return rows

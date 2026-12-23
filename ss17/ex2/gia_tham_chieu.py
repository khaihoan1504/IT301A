"""Giá tham chiếu: giá thấp thứ k trong một danh mục của Lazada."""


def kth_cheapest_v1(prices, k):
    """Giải pháp 1: giá thấp thứ k (1 <= k <= len(prices)); không sửa prices."""
    # Bubble sort toàn bộ bản sao: O(n²) thời gian, O(n) bộ nhớ phụ.
    working = list(prices)
    for end in range(len(working) - 1, 0, -1):
        for index in range(end):
            if working[index] > working[index + 1]:
                working[index], working[index + 1] = working[index + 1], working[index]
    return working[k - 1]


def kth_cheapest_v2(prices, k):
    """Giải pháp 2: giá thấp thứ k (1 <= k <= len(prices)); không sửa prices."""
    # Chọn lần lượt k giá nhỏ nhất: O(nk) thời gian, O(n) bộ nhớ phụ.
    working = list(prices)
    for start in range(k):
        cheapest_index = start
        for index in range(start + 1, len(working)):
            if working[index] < working[cheapest_index]:
                cheapest_index = index
        working[start], working[cheapest_index] = working[cheapest_index], working[start]
    return working[k - 1]


def reference_line(prices, k):
    """Dòng hiển thị giá tham chiếu, dùng giải pháp đã chọn; kiểm tra dữ liệu trước."""
    # Kiểm tra trước rồi dùng giải pháp 2: O(nk) thời gian và O(n) bộ nhớ phụ.
    if not prices:
        return "Không có sản phẩm"
    if k < 1 or k > len(prices):
        return f"k phải từ 1 đến {len(prices)}"
    price = kth_cheapest_v2(prices, k)
    return f"Giá thấp thứ {k}: {price} nghìn"


if __name__ == "__main__":
    prices = [259, 99, 149, 389, 129, 99, 459, 75, 199]
    for k in (1, 2, 3, 9):
        print(reference_line(prices, k), "|", kth_cheapest_v1(prices, k), kth_cheapest_v2(prices, k))
    print(reference_line(prices, 0))
    print(reference_line(prices, 10))
    print(reference_line([], 1))
    print("List gốc:", prices)

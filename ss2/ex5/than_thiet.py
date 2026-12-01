"""Báo cáo khách hàng thân thiết của gian hàng Shopee. Hàm loyal_customers do trợ lý AI viết."""

import time


def loyal_customers(buyers, min_orders):
    """Trả về list mã khách có từ min_orders đơn trở lên, xếp tăng dần theo mã."""
    if not buyers or min_orders <= 0:
        return []

    cleaned = [b.strip().upper() for b in buyers if isinstance(b, str)]
    # Duyệt từng đơn, đếm số đơn của khách đó, thêm vào kết quả nếu đủ điều kiện.
    # Độ phức tạp: O(n), bộ nhớ phụ O(1).
    result = []

    for b in cleaned:
        if cleaned.count(b) >= min_orders and b not in result:
            result.append(b)

    result.sort()
    return result


def loyal_customers_fast(buyers, min_orders):
    """Giải pháp thứ hai do bạn đề xuất: cùng kết quả với loyal_customers nhưng nhanh hơn khi danh sách dài."""
    if not buyers or min_orders <= 0:
        return []

    sorted_buyers = sorted(b.strip().upper() for b in buyers if isinstance(b, str))
    if not sorted_buyers:
        return []

    result = []
    current = sorted_buyers[0]
    count = 1

    for b in sorted_buyers[1:]:
        if b == current:
            count += 1
        else:
            if count >= min_orders:
                result.append(current)
            current = b
            count = 1

    if count >= min_orders:
        result.append(current)

    return result


if __name__ == "__main__":
    # Đoạn chạy thử: đổi dãy mã khách và ngưỡng dưới đây để thử các bộ dữ liệu của bạn
    buyers = ["KH01", "KH02", "KH01", "KH03", "KH01"]
    min_orders = 2
    print("Danh sách đơn:", buyers)
    print(f"Khách có từ {min_orders} đơn:", loyal_customers(buyers, min_orders))
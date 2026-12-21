"""Ghép chuyến đi chung (cùng điểm đón, cùng điểm đến) cho dịch vụ đi chung của Xanh SM."""


def route_of(pickup, dropoff):
    """Có sẵn. Tuyến chuẩn hóa: tuple (điểm đón, điểm đến), bỏ khoảng trắng hai đầu, chữ in hoa."""
    return (pickup.strip().upper(), dropoff.strip().upper())


def match_v1(requests):
    """Duyệt danh sách chờ theo thứ tự đặt; thời gian O(n²) trong trường hợp xấu nhất."""
    pairs = []
    waiting = []
    for customer, pickup, dropoff in requests:
        route = route_of(pickup, dropoff)
        for index, (waiting_route, waiting_customer) in enumerate(waiting):
            if waiting_route == route:
                if waiting_customer != customer:
                    pairs.append((waiting_customer, customer))
                    waiting.pop(index)
                break
        else:
            waiting.append((route, customer))

    return pairs, [customer for _, customer in waiting]


def match_v2(requests):
    """Tra khách chờ theo khóa tuyến bằng dict; thời gian trung bình O(n)."""
    pairs = []
    waiting = {}
    for customer, pickup, dropoff in requests:
        route = route_of(pickup, dropoff)
        waiting_customer = waiting.get(route)
        if waiting_customer is None:
            waiting[route] = customer
        elif waiting_customer != customer:
            pairs.append((waiting_customer, customer))
            del waiting[route]

    # dict giữ thứ tự thêm tuyến và bỏ mục tương ứng khi ghép xong.
    return pairs, list(waiting.values())


def match_lines(requests):
    """Dùng bảng băm rồi định dạng kết quả; thời gian trung bình O(n) với độ dài chuỗi cố định."""
    pairs, waiting = match_v2(requests)
    lines = [f"Ghép {first} + {second}" for first, second in pairs]
    waiting_text = ", ".join(waiting) if waiting else "không có"
    lines.append(f"Còn chờ: {waiting_text}")
    return lines


if __name__ == "__main__":
    requests = [("KH01", "Mỹ Đình", "Nội Bài"), ("KH02", "Hoàn Kiếm", "Nội Bài"), ("KH03", "mỹ đình ", "nội bài"),
                ("KH04", "Nội Bài", "Mỹ Đình"), ("KH05", "Hoàn Kiếm", "Nội Bài"), ("KH06", "Mỹ Đình", "Nội Bài"),
                ("KH06", "Mỹ Đình", "Nội Bài"), ("KH07", "Cầu Giấy", "Hà Đông")]
    for line in match_lines(requests):
        print(line)
    print(match_v1(requests) == match_v2(requests))

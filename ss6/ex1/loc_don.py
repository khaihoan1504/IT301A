"""Dọn danh sách đơn GrabFood của nhà hàng tại chỗ."""


def is_cancelled(status):
    """Có sẵn. True nếu trạng thái là đã hủy (không phân biệt hoa thường, bỏ khoảng trắng hai đầu)."""
    return status.strip().upper() == "CANCELLED"


def remove_cancelled(orders):
    """Xóa tại chỗ mọi đơn đã hủy khỏi orders (list các bộ (mã, trạng thái)), giữ thứ tự đơn còn lại; trả về số đơn đã xóa."""
    size = len(orders)
    write_index = 0
    # Dồn các đơn được giữ vào đầu list; mỗi đơn chỉ được đọc một lần.
    for read_index in range(size):
        order = orders[read_index]
        if not is_cancelled(order[1]):
            orders[write_index] = order
            write_index += 1
    # Chỉ xóa đuôi một lần, không dịch list sau từng đơn hủy.
    del orders[write_index:]
    return size - len(orders)


def keep_last(orders, k):
    """Chỉ giữ k đơn mới nhất (cuối list) tại chỗ, theo đúng thứ tự; trả về số đơn đã bỏ."""
    size = len(orders)
    if k >= size:
        return 0
    keep_count = max(0, k)
    start_index = size - keep_count
    # Dời từ trái sang phải: vị trí ghi luôn đứng trước nguồn chưa đọc.
    for write_index in range(keep_count):
        orders[write_index] = orders[start_index + write_index]
    del orders[keep_count:]
    return start_index


def cleanup_message(orders, k):
    """Dọn đơn đã hủy rồi giữ k đơn mới nhất; trả về dòng thông báo."""
    cancelled = remove_cancelled(orders)
    removed = keep_last(orders, k)
    return f"Đã xóa {cancelled} đơn hủy, bỏ {removed} đơn cũ, còn {len(orders)} đơn."


if __name__ == "__main__":
    orders = [("GF1", "DONE"), ("GF2", "CANCELLED"), ("GF3", " cancelled "), ("GF4", "DONE"),
              ("GF5", "PENDING"), ("GF6", "Cancelled"), ("GF7", "DONE")]
    same = orders
    print("Xóa đơn hủy:", remove_cancelled(orders), "|", orders)
    print("Giữ 3 đơn mới nhất:", keep_last(orders, 3), "|", orders)
    print("Vẫn là cùng một list:", same is orders)
    big = [(f"GF{k}", "CANCELLED" if k % 3 == 0 else "DONE") for k in range(200000)]
    print(cleanup_message(big, 1000), "| đơn đầu:", big[0][0])

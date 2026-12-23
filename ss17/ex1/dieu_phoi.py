"""Thứ tự lấy hàng cho kho Lazada theo mức ưu tiên và giờ đặt."""

LABELS = ["Hỏa tốc", "Nhanh", "Tiêu chuẩn"]


def priority_rank(label):
    """Hạng của mức ưu tiên (0 = Hỏa tốc, 1 = Nhanh, 2 = Tiêu chuẩn), không phân biệt hoa thường và khoảng trắng; sai thì -1."""
    normalized_label = label.strip().casefold()
    for rank, standard_label in enumerate(LABELS):
        if normalized_label == standard_label.casefold():
            return rank
    return -1


def time_to_minutes(text):
    """Đổi "HH:MM" (00:00 đến 23:59) ra số phút từ 0 giờ; sai dạng thì -1."""
    if len(text) != 5 or text[2] != ":":
        return -1
    digits = text[:2] + text[3:]
    if not (digits.isascii() and digits.isdigit()):
        return -1
    hours = int(text[:2])
    minutes = int(text[3:])
    if hours > 23 or minutes > 59:
        return -1
    return hours * 60 + minutes


def dispatch_order(orders):
    """Các dòng thứ tự lấy hàng: đơn hợp lệ đã xếp, rồi các dòng "Bỏ qua ..." theo thứ tự nhận."""
    if not orders:
        return ["Không có đơn"]

    valid_orders = []
    skipped = []
    for code, label, time_text in orders:
        rank = priority_rank(label)
        if rank == -1:
            skipped.append(f"Bỏ qua {code}: mức ưu tiên '{label}' không hợp lệ")
            continue
        minutes = time_to_minutes(time_text)
        if minutes == -1:
            skipped.append(f"Bỏ qua {code}: giờ '{time_text}' không hợp lệ")
            continue
        valid_orders.append((rank, minutes, code))

    # Insertion sort chỉ dịch các đơn đứng sai vị trí, phù hợp danh sách gần xếp xong.
    for index in range(1, len(valid_orders)):
        current = valid_orders[index]
        position = index - 1
        while position >= 0 and valid_orders[position] > current:
            valid_orders[position + 1] = valid_orders[position]
            position -= 1
        valid_orders[position + 1] = current

    lines = []
    for rank, minutes, code in valid_orders:
        time_text = f"{minutes // 60:02d}:{minutes % 60:02d}"
        lines.append(f"{code} | {LABELS[rank]} | {time_text}")
    return lines + skipped


if __name__ == "__main__":
    orders = [("LZ1001", "Tiêu chuẩn", "08:05"), ("LZ1002", "Nhanh", "08:20"),
              ("LZ1003", " hỏa tốc ", "08:40"), ("LZ1004", "Nhanh", "07:55"),
              ("LZ1005", "Siêu tốc", "08:00"), ("LZ1006", "Hỏa tốc", "08:40"),
              ("LZ1007", "Nhanh", "25:10"), ("LZ0999", "Hỏa tốc", "08:40")]
    for line in dispatch_order(orders):
        print(line)
    print(dispatch_order([]))

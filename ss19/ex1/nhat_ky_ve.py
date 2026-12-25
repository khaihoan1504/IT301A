"""Hợp nhất nhật ký giao dịch vé từ hai máy chủ FUTA."""


def merge_logs(log_a, log_b):
    """Trộn hai nhật ký đã xếp theo thời điểm; cùng thời điểm thì bản ghi máy chủ A trước; bỏ bản ghi trùng mã giao dịch. Trả (list mới, số bản bỏ)."""
    merged = []
    seen = set()
    dropped = 0
    i = 0
    j = 0
    while i < len(log_a) or j < len(log_b):
        if j == len(log_b) or (i < len(log_a) and log_a[i][0] <= log_b[j][0]):
            record = log_a[i]
            i += 1
        else:
            record = log_b[j]
            j += 1

        transaction = record[1]
        if transaction in seen:
            dropped += 1
        else:
            seen.add(transaction)
            merged.append(record)
    return merged, dropped


def valid_tickets(log):
    """Duyệt nhật ký đã hợp nhất; trả (list mã vé còn hiệu lực theo thứ tự bán, list cảnh báo)."""
    active = {}
    warnings = []
    for time_text, transaction, action, ticket in log:
        if action == "bán":
            if ticket in active:
                warnings.append(f"{time_text} {transaction}: vé {ticket} đã bán")
            else:
                active[ticket] = None
        elif action == "hủy":
            if ticket in active:
                del active[ticket]
            else:
                warnings.append(f"{time_text} {transaction}: hủy vé {ticket} chưa bán")
        else:
            warnings.append(f"{time_text} {transaction}: loại giao dịch lạ {action}")
    return list(active), warnings


def report(log_a, log_b):
    """Các dòng báo cáo cuối ngày."""
    merged, dropped = merge_logs(log_a, log_b)
    active, warnings = valid_tickets(merged)
    lines = [f"Giao dịch: {len(merged)} | Bỏ trùng: {dropped} | Vé còn hiệu lực: {len(active)}"]
    lines.extend(f"Cảnh báo {warning}" for warning in warnings)
    return lines


if __name__ == "__main__":
    log_a = [("07:00:05", "G01", "bán", "V101"), ("07:00:09", "G02", "bán", "V102"),
             ("07:02:00", "G04", "hủy", "V101"), ("07:05:30", "G06", "hủy", "V109")]
    log_b = [("07:00:05", "G01", "bán", "V101"), ("07:00:09", "G03", "bán", "V103"),
             ("07:02:00", "G04", "hủy", "V101"), ("07:03:10", "G05", "bán", "V102"), ("07:07:00", "G07", "đổi", "V103")]
    merged, dropped = merge_logs(log_a, log_b)
    print("Thứ tự:", ", ".join(r[1] for r in merged), "| bỏ", dropped)
    print("\n".join(report(log_a, log_b)))
    print(report([], []))

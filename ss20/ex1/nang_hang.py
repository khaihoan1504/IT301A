"""Danh sách chờ nâng hạng ghế của Vietnam Airlines: xếp ưu tiên theo nhiều tiêu chí bằng một khóa tuple."""

TIERS = ("Bạch kim", "Vàng", "Titan", "Bạc", "Thường")  # thứ tự ưu tiên giảm dần
TIER_RANK = {name: k for k, name in enumerate(TIERS)}    # Bạch kim -> 0, ..., Thường -> 4


def make_waitlist():
    """Có sẵn. Dữ liệu mẫu: list (mã, tên, hạng thẻ, điểm tích lũy, giờ check-in) theo thứ tự đăng ký chờ."""
    return [("VN1001", "An", "Bạc", 52000, "06:40"), ("VN1002", "Bình", "Vàng", 88000, "06:55"),
            ("VN1003", "Chi", "Bạch kim", 150000, "07:20"), ("VN1004", "Dũng", "Vàng", 88000, "06:30"),
            ("VN1005", "Giang", "Titan", 61000, "06:10"), ("VN1006", "Hà", "Thường", 0, "06:05"),
            ("VN1007", "Khánh", "Vàng", 120000, "07:05")]


def check_tier(text):
    """Chuẩn hóa hạng thẻ (không phân biệt hoa thường, bỏ khoảng trắng thừa); trả tên đúng trong TIERS."""
    normalized = " ".join(text.split()).casefold()
    for tier in TIERS:
        if tier.casefold() == normalized:
            return tier
    raise ValueError("Hạng thẻ phải là một trong: " + ", ".join(TIERS))


def _read_integer(text, minimum, maximum, error):
    try:
        value = int(text)
    except ValueError:
        raise ValueError(error) from None
    if not minimum <= value <= maximum:
        raise ValueError(error)
    return value


def _check_time(text):
    text = text.strip()
    error = "Giờ check-in phải có dạng HH:MM"
    if len(text) != 5 or text[2] != ":":
        raise ValueError(error)
    digits = text[:2] + text[3:]
    if not (digits.isascii() and digits.isdigit()):
        raise ValueError(error)
    if int(text[:2]) > 23 or int(text[3:]) > 59:
        raise ValueError(error)
    return text


def add_passenger(waitlist, code, name, tier_text, points_text, time_text):
    """Thêm hành khách vào cuối danh sách chờ; trả mã. Kiểm tra theo thứ tự: mã, trùng mã, tên, hạng, điểm, giờ."""
    code = code.strip().upper()
    digits = code[2:]
    if len(code) != 6 or not code.startswith("VN"):
        raise ValueError("Mã hành khách phải có dạng VN và 4 chữ số")
    if not (digits.isascii() and digits.isdigit()):
        raise ValueError("Mã hành khách phải có dạng VN và 4 chữ số")
    if any(passenger[0] == code for passenger in waitlist):
        raise ValueError(f"Hành khách đã trong danh sách chờ: {code}")

    name = name.strip()
    if not name:
        raise ValueError("Tên hành khách không được để trống")
    tier = check_tier(tier_text)
    points = _read_integer(
        points_text, 0, 10000000,
        "Điểm tích lũy phải là số nguyên từ 0 đến 10000000",
    )
    time_text = _check_time(time_text)
    waitlist.append((code, name, tier, points, time_text))
    return code


def priority_list(waitlist):
    """List MỚI theo thứ tự ưu tiên: hạng thẻ cao trước, điểm cao trước, check-in sớm trước, mã nhỏ trước.

    Một lần sorted với khóa tuple; hạng thẻ so bằng TIER_RANK, không so chuỗi tên hạng; không sửa waitlist.
    """
    return sorted(waitlist, key=lambda row: (TIER_RANK[row[2]], -row[3], row[4], row[0]))


def upgrade(waitlist, seats_text):
    """Cấp k ghế hạng Thương gia cho k người đầu danh sách ưu tiên: xóa họ khỏi waitlist, trả list người được cấp."""
    if not waitlist:
        raise ValueError("Danh sách chờ đang trống")
    seats = _read_integer(seats_text, 1, len(waitlist), f"Số ghế phải từ 1 đến {len(waitlist)}")
    selected = priority_list(waitlist)[:seats]
    selected_codes = {passenger[0] for passenger in selected}
    waitlist[:] = [passenger for passenger in waitlist if passenger[0] not in selected_codes]
    return selected

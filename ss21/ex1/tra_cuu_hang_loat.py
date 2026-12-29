"""Tra cứu hàng loạt mã vận đơn ở bưu cục GHN bằng tìm kiếm nhị phân có đếm bước."""


def normalize(code):
    """Có sẵn. Bỏ khoảng trắng hai đầu, đổi sang chữ hoa."""
    return code.strip().upper()


def is_strictly_sorted(codes):
    """True nếu codes tăng ngặt (đã xếp tăng dần, không có mã trùng)."""
    for index in range(1, len(codes)):
        if codes[index - 1] >= codes[index]:
            return False
    return True


def find_code(codes, code):
    """Tìm nhị phân code trong codes tăng ngặt; trả (vị trí hoặc None, số lần xét codes[mid])."""
    left = 0
    right = len(codes) - 1
    steps = 0
    while left <= right:
        middle = (left + right) // 2
        current = codes[middle]
        steps += 1
        if current == code:
            return middle, steps
        if current < code:
            left = middle + 1
        else:
            right = middle - 1
    return None, steps


def lookup_report(codes, queries):
    """List dòng báo cáo cho từng lượt tra và một dòng tổng; list mã sai thứ tự trả một dòng thông báo."""
    if not is_strictly_sorted(codes):
        return ["Danh sách mã chưa xếp tăng dần hoặc có mã trùng"]

    lines = []
    lookups = 0
    binary_steps = 0
    linear_steps = 0
    for query in queries:
        code = normalize(query)
        if not code:
            lines.append("(trống): bỏ qua")
            continue

        position, steps = find_code(codes, code)
        lookups += 1
        binary_steps += steps
        if position is None:
            linear_steps += len(codes)
            lines.append(f"{code}: không có, {steps} bước")
        else:
            linear_steps += position + 1
            lines.append(f"{code}: vị trí {position}, {steps} bước")

    lines.append(
        f"Tổng: {lookups} lượt, {binary_steps} bước nhị phân, {linear_steps} bước tuần tự"
    )
    return lines


if __name__ == "__main__":
    codes = ["GH10021", "GH10047", "GH10052", "GH10088", "GH10113", "GH10160", "GH10194", "GH10230"]
    for line in lookup_report(codes, ["GH10088", " gh10021 ", "GH10230", "GH10100", "  "]):
        print(line)
    print(lookup_report(["GH10047", "GH10021", "GH10088"], ["GH10021"]))
    print(lookup_report(["GH10021", "GH10021"], ["GH10021"]))
    print(lookup_report([], ["GH10021"]))

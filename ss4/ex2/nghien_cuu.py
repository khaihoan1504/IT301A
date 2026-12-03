"""Đo độ sâu đệ quy mặc định và ở giới hạn 5.000 trong tiến trình con.

Nguồn: https://docs.python.org/3.12/library/sys.html#sys.setrecursionlimit
Chạy: python nghien_cuu.py
"""
import json
from pathlib import Path
import platform
import subprocess
import sys


def descend(depth):
    """Tạo depth cạnh đệ quy, tức depth + 1 lời gọi đồng thời của descend."""
    if depth == 0:
        return 0
    return 1 + descend(depth - 1)


def measure_depth(requested_limit):
    """Tìm nhị phân độ sâu lớn nhất với cùng một vị trí gọi trong chương trình."""
    if requested_limit is not None:
        sys.setrecursionlimit(requested_limit)
    limit = sys.getrecursionlimit()
    low, high = 0, limit
    while low < high:
        middle = (low + high + 1) // 2
        try:
            descend(middle)
        except RecursionError:
            high = middle - 1
        else:
            low = middle

    # Xác minh cả biên thành công và biên thất bại.
    assert descend(low) == low
    try:
        descend(low + 1)
    except RecursionError:
        pass
    else:
        raise AssertionError("Chưa tìm được biên độ sâu")
    return {"limit": limit, "depth": low, "active_calls": low + 1}


def main():
    if len(sys.argv) == 3 and sys.argv[1] == "--worker":
        requested_limit = None if sys.argv[2] == "default" else int(sys.argv[2])
        print(json.dumps(measure_depth(requested_limit)))
        return

    print("Python", platform.python_version(), "|", platform.platform())
    print("Thiết lập | Giới hạn | Độ sâu depth lớn nhất | Số lời gọi descend đồng thời")
    for setting in ("default", "5000"):
        # Việc đổi giới hạn và thử đệ quy chỉ ảnh hưởng tiến trình con.
        process = subprocess.run(
            [sys.executable, str(Path(__file__).resolve()), "--worker", setting],
            capture_output=True, text=True, timeout=20,
        )
        if process.returncode != 0:
            print(f"{setting} | tiến trình con dừng với mã {process.returncode}")
            if process.stderr:
                print(process.stderr.strip())
            continue
        result = json.loads(process.stdout)
        print(f"{setting} | {result['limit']} | {result['depth']} | {result['active_calls']}")
    print("Độ sâu đo được phụ thuộc cả các frame bên ngoài descend và môi trường chạy.")
    print("Nếu kế hoạch tăng tới 5.000 tháng, giữ vòng lặp và đổi LIMIT_MONTHS thành 5000.")


if __name__ == "__main__":
    main()

"""Chương trình menu dòng lệnh tìm tài xế gần nhất Ahamove. Chạy: python main.py"""
from tai_xe_gan import make_drivers, add_driver, nearest_v1, nearest_v2, benchmark


def show_menu():
    """Có sẵn. In menu chính."""
    print()
    print("===== AHAMOVE - TÀI XẾ GẦN NHẤT =====")
    print("1. Tìm k tài xế gần nhất")
    print("2. Thêm tài xế đang rảnh")
    print("3. Chọn giải pháp")
    print("4. Đo so sánh hai giải pháp")
    print("5. Thoát")


def main():
    """Vòng lặp menu; bắt đầu với giải pháp 2; lỗi dữ liệu in "Lỗi: <thông báo>"."""
    drivers = make_drivers()
    solution = "2"
    while True:
        show_menu()
        try:
            choice = input("Chọn chức năng (1-5): ").strip()
            if choice == "1":
                k_text = input("Số tài xế cần tìm: ")
                if solution == "1":
                    result = nearest_v1(drivers, k_text)
                else:
                    result = nearest_v2(drivers, k_text)
                parts = []
                for code, distance in result:
                    parts.append(f"{code} ({distance} m)")
                print(f"Giải pháp {solution}: " + ", ".join(parts))
            elif choice == "2":
                code = input("Mã tài xế: ")
                distance_text = input("Khoảng cách (m): ")
                code = add_driver(drivers, code, distance_text)
                print(f"Đã thêm {code}")
            elif choice == "3":
                selected = input("Chọn giải pháp (1-2): ").strip()
                if selected not in ("1", "2"):
                    raise ValueError("Giải pháp phải là 1 hoặc 2")
                solution = selected
                print(f"Đang dùng giải pháp {solution}")
            elif choice == "4":
                print("n | giải pháp 1 (ms) | giải pháp 2 (ms)")
                for n, v1_ms, v2_ms in benchmark():
                    print(f"{n} | {v1_ms:.1f} | {v2_ms:.1f}")
            elif choice == "5":
                print("Tạm biệt!")
                return
            else:
                print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.")
        except ValueError as error:
            print(f"Lỗi: {error}")
        except EOFError:
            return


if __name__ == "__main__":
    main()

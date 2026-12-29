"""Chương trình menu dòng lệnh tra bưu gửi VNPost. Chạy: python main.py"""
from buu_gui import Tracker, make_codes, check_code, benchmark


def show_menu():
    """Có sẵn. In menu chính."""
    print()
    print("===== VNPOST - TRA BƯU GỬI EMS =====")
    print("1. Xem bưu gửi trong kho")
    print("2. Nhận bưu gửi")
    print("3. Phát xong bưu gửi")
    print("4. Kiểm tra hàng loạt")
    print("5. Đo so sánh list và set")
    print("6. Thoát")


def main():
    """Vòng lặp menu: đọc lựa chọn 1-6; lỗi dữ liệu in "Lỗi: <thông báo>"."""
    tracker = Tracker(make_codes())
    while True:
        show_menu()
        try:
            choice = input("Chọn chức năng (1-6): ").strip()
            if choice == "1":
                for position, code in enumerate(tracker.codes):
                    print(f"{position}. {code}")
            elif choice == "2":
                code, position = tracker.add(input("Số hiệu: "))
                print(f"Đã nhận {code} ở vị trí {position}")
            elif choice == "3":
                code = tracker.deliver(input("Số hiệu: "))
                print(f"Đã phát {code}")
            elif choice == "4":
                found, missing = tracker.batch(input("Các số hiệu: "))
                print(f"Có {len(found)}/{len(found) + len(missing)} số hiệu trong kho")
                if missing:
                    print("Không có: " + ", ".join(missing))
            elif choice == "5":
                print("n | list nhị phân (ms) | set (ms) | list (KB) | set (KB)")
                for count, list_ms, set_ms, list_kb, set_kb in benchmark():
                    print(f"{count} | {list_ms:.1f} | {set_ms:.1f} | {list_kb:.0f} | {set_kb:.0f}")
            elif choice == "6":
                print(f"Kho còn {len(tracker.codes)} bưu gửi. Tạm biệt!")
                return
            else:
                print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 6.")
        except ValueError as error:
            print(f"Lỗi: {error}")
        except EOFError:
            return


if __name__ == "__main__":
    main()

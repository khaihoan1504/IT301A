"""Chương trình menu dòng lệnh tính tốc độ bốc dỡ Gemadept. Chạy: python main.py"""
from toc_do_boc_do import make_ships, hours_needed, check_hours, choose, add_ship, benchmark


def show_menu():
    """Có sẵn. In menu chính."""
    print()
    print("===== GEMADEPT - TỐC ĐỘ BỐC DỠ NHỎ NHẤT =====")
    print("1. Xem hàng chờ cập bến")
    print("2. Thêm tàu")
    print("3. Chọn giải pháp")
    print("4. Tìm tốc độ nhỏ nhất")
    print("5. Đo so sánh hai giải pháp")
    print("6. Thoát")


def main():
    """Vòng lặp menu; bắt đầu với giải pháp 2; lỗi dữ liệu in "Lỗi: <thông báo>"."""
    ships = make_ships()
    solution = "2"
    find_speed = choose(solution)
    while True:
        show_menu()
        try:
            choice = input("Chọn chức năng (1-6): ").strip()
            if choice == "1":
                for code, count in ships:
                    print(f"{code} | {count} container")
            elif choice == "2":
                code = input("Mã tàu: ")
                count_text = input("Số container: ")
                code = add_ship(ships, code, count_text)
                print(f"Đã thêm {code}")
            elif choice == "3":
                print("1. Thử lần lượt")
                print("2. Tìm nhị phân trên tốc độ")
                selected = input("Chọn giải pháp (1-2): ").strip()
                find_speed = choose(selected)
                solution = selected
                print(f"Đang dùng giải pháp {solution}")
            elif choice == "4":
                hours = check_hours(input("Số giờ cho phép: "))
                speed, checks = find_speed(ships, hours)
                for code, count in ships:
                    ship_hours = (count + speed - 1) // speed
                    print(f"{code} | {count} container | {ship_hours} giờ")
                total = hours_needed(ships, speed)
                print(f"Tốc độ nhỏ nhất: {speed} container/giờ, tổng {total}/{hours} giờ")
                print(f"Giải pháp {solution}: {checks} lần kiểm tra")
            elif choice == "5":
                print("n | giải pháp 1 (ms) | giải pháp 2 (ms) | kiểm tra 1 | kiểm tra 2")
                for count, v1_ms, v2_ms, checks_v1, checks_v2 in benchmark():
                    print(f"{count} | {v1_ms:.1f} | {v2_ms:.1f} | {checks_v1} | {checks_v2}")
            elif choice == "6":
                print("Tạm biệt!")
                return
            else:
                print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 6.")
        except ValueError as error:
            print(f"Lỗi: {error}")
        except EOFError:
            return


if __name__ == "__main__":
    main()

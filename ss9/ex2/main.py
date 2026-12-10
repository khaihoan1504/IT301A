"""Chương trình menu dòng lệnh hành trình Vietnam Airlines. Chạy: python main.py"""
from hanh_trinh import make_route, add_airport, reverse_v1, reverse_v2, benchmark

SIZES = (1000, 2000, 4000)


def show_menu():
    """Có sẵn. In menu chính."""
    print()
    print("===== VIETNAM AIRLINES - HÀNH TRÌNH NHIỀU CHẶNG =====")
    print("1. Xem hành trình")
    print("2. Thêm sân bay")
    print("3. Đảo chiều hành trình")
    print("4. Đo so sánh hai giải pháp")
    print("5. Thoát")


def main():
    """Vòng lặp menu: đọc lựa chọn 1-5; lỗi dữ liệu in "Lỗi: <thông báo>"."""
    route = make_route()
    while True:
        show_menu()
        try:
            choice = input("Chọn chức năng (1-5): ").strip()
            if choice == "1":
                print(route.to_text())
            elif choice == "2":
                code = add_airport(route, input("Mã sân bay: "))
                print(f"Đã thêm {code}.")
            elif choice == "3":
                print("1. Giải pháp 1  2. Giải pháp 2")
                method = input("Chọn giải pháp: ").strip()
                if method == "1":
                    reverse_v1(route)
                elif method == "2":
                    reverse_v2(route)
                else:
                    print("Lựa chọn không hợp lệ.")
                    continue
                print("Chiều về: " + route.to_text())
            elif choice == "4":
                print("n | giải pháp 1 (ms) | giải pháp 2 (ms)")
                for n, ms_v1, ms_v2 in benchmark(SIZES):
                    print(f"{n} | {ms_v1:.3f} | {ms_v2:.3f}")
            elif choice == "5":
                print("Chúc quý khách thượng lộ bình an!")
                break
            else:
                print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.")
        except ValueError as error:
            print(f"Lỗi: {error}")
        except (EOFError, KeyboardInterrupt):
            print()
            break


if __name__ == "__main__":
    main()

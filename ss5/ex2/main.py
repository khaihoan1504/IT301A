"""Chương trình menu dòng lệnh quầy đổi tiền Tết Vietcombank. Chạy: python main.py"""
from doi_tien import money, parse_amount, count_ways_v1, count_ways_v2, fewest_notes, benchmark

AMOUNTS = (500000, 1000000, 1500000)


def show_menu():
    """Có sẵn. In menu chính."""
    print()
    print("===== VIETCOMBANK HOÀN KIẾM - ĐỔI TIỀN MỚI =====")
    print("1. Phương án ít tờ nhất")
    print("2. Số cách đổi")
    print("3. Lịch sử đổi trong phiên")
    print("4. Đo so sánh hai giải pháp")
    print("5. Thoát")


def main():
    """Vòng lặp menu: đọc lựa chọn 1-5; lỗi dữ liệu in "Lỗi: <thông báo>"."""
    history = []
    while True:
        show_menu()
        try:
            choice = input("Chọn chức năng (1-5): ").strip()
            if choice == "1":
                amount = parse_amount(input("Số tiền đổi (đồng): "))
                notes = fewest_notes(amount)
                print("Đổi: " + ", ".join(f"{count} tờ {money(denomination)}"
                                         for denomination, count in notes))
                history.append(amount)
            elif choice == "2":
                print("1. Giải pháp 1  2. Giải pháp 2")
                method = input("Chọn giải pháp: ").strip()
                if method not in ("1", "2"):
                    print("Lựa chọn không hợp lệ.")
                    continue
                amount = parse_amount(input("Số tiền đổi (đồng): "))
                count = count_ways_v1(amount) if method == "1" else count_ways_v2(amount)
                print(f"Có {count} cách đổi {money(amount)}.")
            elif choice == "3":
                if not history:
                    print("Chưa có lượt đổi nào.")
                else:
                    for amount in history:
                        print(f"Đã đổi: {money(amount)}")
            elif choice == "4":
                print("số tiền | giải pháp 1 (ms) | giải pháp 2 (ms)")
                for amount, ms_v1, ms_v2 in benchmark(AMOUNTS):
                    print(f"{money(amount)} | {ms_v1:.3f} | {ms_v2:.3f}")
            elif choice == "5":
                print("Chúc mừng năm mới! Hẹn gặp lại.")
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

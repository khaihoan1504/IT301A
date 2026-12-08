"""Chương trình menu dòng lệnh minigame Shopee. Chạy: python main.py"""
from lac_xu import make_turns, add_turn, parse_user_id, unique_v1, unique_v2, count_turns, benchmark

SIZES = (2000, 4000, 8000)


def show_menu():
    """Có sẵn. In menu chính."""
    print()
    print("===== SHOPEE - MINIGAME LẮC XU =====")
    print("1. Ghi lượt tham gia")
    print("2. Danh sách người chơi")
    print("3. Số lượt của một người")
    print("4. Đo so sánh hai giải pháp")
    print("5. Thoát")


def main():
    """Vòng lặp menu: đọc lựa chọn 1-5; lỗi dữ liệu in "Lỗi: <thông báo>"."""
    turns = make_turns()
    while True:
        show_menu()
        try:
            choice = input("Chọn chức năng (1-5): ").strip()
            if choice == "1":
                user = add_turn(turns, input("Mã người dùng: "))
                print(f"Đã ghi lượt của {user:06d}. Tổng {len(turns)} lượt.")
            elif choice == "2":
                print("1. Giải pháp 1  2. Giải pháp 2")
                method = input("Chọn giải pháp: ").strip()
                if method == "1":
                    users = unique_v1(turns)
                elif method == "2":
                    users = unique_v2(turns)
                else:
                    print("Lựa chọn không hợp lệ.")
                    continue
                print(f"{len(users)} người chơi: " + ", ".join(f"{user:06d}" for user in users[:10]))
            elif choice == "3":
                user = parse_user_id(input("Mã người dùng: "))
                print(f"{user:06d} đã lắc {count_turns(turns, user)} lượt.")
            elif choice == "4":
                print("n | giải pháp 1 (ms) | giải pháp 2 (ms)")
                for n, ms_v1, ms_v2 in benchmark(SIZES):
                    print(f"{n} | {ms_v1:.3f} | {ms_v2:.3f}")
            elif choice == "5":
                print("Đã khóa minigame. Tạm biệt!")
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

"""Chương trình menu dòng lệnh xếp pallet kho Vinamilk. Chạy: python main.py"""
from xep_pallet import ways, count_calls, layouts, parse_length, benchmark

SIZES = (20, 24, 28)


def show_menu():
    """Có sẵn. In menu chính."""
    print()
    print("===== VINAMILK BÌNH DƯƠNG - XẾP PALLET =====")
    print("1. Số cách xếp một dãy kệ")
    print("2. Số lời gọi của bản không nhớ")
    print("3. Liệt kê các cách xếp")
    print("4. Đo bản không nhớ và bản lru_cache")
    print("5. Thoát")


def main():
    """Vòng lặp menu: đọc lựa chọn 1-5; lỗi dữ liệu in "Lỗi: <thông báo>"."""
    while True:
        show_menu()
        try:
            choice = input("Chọn chức năng (1-5): ").strip()
            if choice == "1":
                n = parse_length(input("Chiều dài dãy kệ (m): "), 1000)
                value, method = ways(n)
                value_text = str(value)
                if len(value_text) > 30:
                    value_text = f"số có {len(value_text)} chữ số"
                print(f"Dãy {n} m có {value_text} cách xếp (tính bằng {method}).")
            elif choice == "2":
                n = parse_length(input("Chiều dài dãy kệ (m): "), 30)
                print(f"Bản không nhớ gọi hàm {count_calls(n)} lần với n = {n}.")
            elif choice == "3":
                n = parse_length(input("Chiều dài dãy kệ (m): "), 8)
                result = layouts(n)
                print(f"{len(result)} cách: " + ", ".join(result))
            elif choice == "4":
                print("n | không nhớ (ms) | lru_cache (ms)")
                for n, ms_naive, ms_cached in benchmark(SIZES):
                    print(f"{n} | {ms_naive:.3f} | {ms_cached:.3f}")
            elif choice == "5":
                print("Đã lưu phương án xếp kho. Tạm biệt!")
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

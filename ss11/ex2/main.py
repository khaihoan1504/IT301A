"""Chương trình menu dòng lệnh công thức khuyến mãi Haravan. Chạy: python main.py"""
from cong_thuc import Shop, money, eval_v1, eval_v2, set_formula, promo_prices, benchmark, INVALID

SIZES = (1000, 2000, 4000)


def show_menu():
    """Có sẵn. In menu chính."""
    print()
    print("===== HARAVAN - CÔNG THỨC KHUYẾN MÃI =====")
    print("1. Xem giá khuyến mãi")
    print("2. Đổi công thức")
    print("3. Thử công thức với một giá")
    print("4. Đo so sánh hai giải pháp")
    print("5. Thoát")


def main():
    """Vòng lặp menu: đọc lựa chọn 1-5; lỗi dữ liệu in "Lỗi: <thông báo>"."""
    shop = Shop()
    while True:
        show_menu()
        try:
            choice = input("Chọn chức năng (1-5): ").strip()
            if choice == "1":
                print(f"Công thức: {shop.formula}")
                for code, name, price, promo in promo_prices(shop):
                    print(f"{code} | {name} | {money(price)} -> {money(promo)}")
            elif choice == "2":
                formula = set_formula(shop, input("Công thức: "))
                print(f"Đã áp dụng: {formula}")
            elif choice == "3":
                print("1. Giải pháp 1  2. Giải pháp 2")
                method = input("Chọn giải pháp: ").strip()
                if method not in ("1", "2"):
                    print("Lựa chọn không hợp lệ.")
                    continue
                formula = input("Công thức: ")
                try:
                    price = int(input("Giá gốc: ").strip())
                except ValueError:
                    raise ValueError(INVALID) from None
                result = eval_v1(formula, price) if method == "1" else eval_v2(formula, price)
                print(f"Kết quả: {money(result)}")
            elif choice == "4":
                print("n | giải pháp 1 (ms) | giải pháp 2 (ms)")
                for n, ms_v1, ms_v2 in benchmark(SIZES):
                    print(f"{n} | {ms_v1:.3f} | {ms_v2:.3f}")
            elif choice == "5":
                print("Đã lưu công thức. Tạm biệt!")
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

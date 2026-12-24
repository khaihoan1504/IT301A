"""Chương trình menu dòng lệnh hàng chờ pha chế The Coffee House. Chạy: python main.py"""
from hang_cho_pha import make_orders, add_order, insertion_view, serve, bench


def show_menu():
    """Có sẵn. In menu chính."""
    print()
    print("===== THE COFFEE HOUSE - HÀNG CHỜ PHA CHẾ =====")
    print("1. Xem hàng chờ")
    print("2. Nhận đơn")
    print("3. Pha xong đơn sớm nhất")
    print("4. Đo hai cách xếp")
    print("5. Thoát")


def main():
    """Vòng lặp menu; lỗi dữ liệu in "Lỗi: <thông báo>"."""
    orders = make_orders()
    while True:
        show_menu()
        try:
            choice = input("Chọn chức năng (1-5): ").strip()
            if choice == "1":
                view = insertion_view(orders)
                if not view:
                    print("Không có đơn chờ")
                else:
                    for number, order in enumerate(view, start=1):
                        code, time_text, drink = order
                        print(f"{number}. {time_text} | {code} | {drink}")
            elif choice == "2":
                code = input("Mã đơn: ")
                time_text = input("Giờ đặt (HH:MM): ")
                drink = input("Món: ")
                code = add_order(orders, code, time_text, drink)
                print(f"Đã nhận {code}")
            elif choice == "3":
                code, time_text, drink = serve(orders)
                print(f"Mời nhận {code}: {drink} (đặt lúc {time_text})")
            elif choice == "4":
                print("n | Insertion (ms) | Selection (ms) | bản chép (byte)")
                for size in (1000, 2000, 4000):
                    n, insertion_ms, selection_ms, copied_bytes = bench(size)
                    print(f"{n} | {insertion_ms:.1f} | {selection_ms:.1f} | {copied_bytes}")
            elif choice == "5":
                print(f"Còn {len(orders)} đơn chờ. Tạm biệt!")
                return
            else:
                print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.")
        except ValueError as error:
            print(f"Lỗi: {error}")
        except EOFError:
            return


if __name__ == "__main__":
    main()

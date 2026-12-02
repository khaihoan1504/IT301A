"""Chương trình menu dòng lệnh sổ đơn The Coffee House. Chạy: python main.py"""
from bao_cao_ca import DRINKS, make_orders, report_fast, add_order, find_order, benchmark

SIZES = (5000, 10000, 20000)


def show_menu():
    """Có sẵn. In menu chính."""
    print()
    print("===== THE COFFEE HOUSE HỒ CON RÙA - SỔ ĐƠN =====")
    print("1. Ghi đơn mới")
    print("2. Báo cáo cuối ca")
    print("3. Tra cứu đơn")
    print("4. Đo so sánh bản cũ và bản mới")
    print("5. Thoát")


def add_menu(orders):
    """Chức năng 1: in thực đơn đánh số, hỏi số thứ tự món và số ly; in đơn mới hoặc "Lỗi: <thông báo>"."""
    for index, drink in enumerate(DRINKS, 1):
        print(f"{index}. {drink}")
    drink = input("Chọn món: ")
    cups = input("Số ly: ")
    try:
        order = add_order(orders, drink, cups)
    except ValueError as error:
        print(f"Lỗi: {error}")
    else:
        print(f"Đã ghi {order[0]}: {order[2]} ly {order[1]}.")


def report_menu(orders):
    """Chức năng 2: báo cáo bằng report_fast với top = 3."""
    total, count, best, best_cups, recent = report_fast(orders, 3)
    if not orders:
        print("Ca này chưa có đơn nào.")
        return
    print(f"Tổng: {total} ly, {count} món.")
    print(f"Bán chạy nhất: {best} ({best_cups} ly).")
    print("3 đơn gần nhất: " + ", ".join(recent))


def benchmark_menu():
    """Chức năng 4: in bảng thời gian bản cũ và bản mới với n = 5.000, 10.000, 20.000."""
    print("n | bản cũ (ms) | bản mới (ms)")
    previous = None
    for n, ms_slow, ms_fast in benchmark(SIZES):
        ratio_slow = f" (x{ms_slow / previous[0]:.1f})" if previous else ""
        ratio_fast = f" (x{ms_fast / previous[1]:.1f})" if previous else ""
        print(f"{n} | {ms_slow:.3f}{ratio_slow} | {ms_fast:.3f}{ratio_fast}")
        previous = ms_slow, ms_fast


def main():
    """Vòng lặp menu: đọc lựa chọn 1-5; lựa chọn sai in thông báo và hỏi lại."""
    orders = make_orders()
    while True:
        show_menu()
        try:
            choice = input("Chọn chức năng (1-5): ").strip()
            if choice == "1":
                add_menu(orders)
            elif choice == "2":
                report_menu(orders)
            elif choice == "3":
                order = find_order(orders, input("Mã đơn: "))
                if order is None:
                    print("Không tìm thấy đơn.")
                else:
                    print(f"{order[0]}: {order[2]} ly {order[1]}.")
            elif choice == "4":
                benchmark_menu()
            elif choice == "5":
                print("Đã chốt ca. Hẹn gặp lại!")
                break
            else:
                print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.")
        except (EOFError, KeyboardInterrupt):
            print()
            break


if __name__ == "__main__":
    main()

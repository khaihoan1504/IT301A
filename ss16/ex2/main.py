"""Chương trình menu dòng lệnh tồn kho Coolmate. Chạy: python main.py"""
from ton_kho import StockV1, StockV2, make_store, parse, switch, benchmark

SIZES = (2000, 4000, 8000)


def show_menu():
    """Có sẵn. In menu chính."""
    print()
    print("===== COOLMATE - TỒN KHO =====")
    print("1. Tra tồn theo mã")
    print("2. Nhập kho")
    print("3. Xuất kho")
    print("4. Chọn giải pháp sổ tồn")
    print("5. Đo so sánh hai giải pháp")
    print("6. Thoát")


def main():
    """Vòng lặp menu: đọc lựa chọn 1-6; lỗi dữ liệu in "Lỗi: <thông báo>"."""
    store = make_store()
    while True:
        show_menu()
        try:
            choice = input("Chọn chức năng (1-6): ").strip()
            if choice == "1":
                sku = input("Mã SKU: ").strip().upper()
                print(f"{sku}: tồn {store.stock.qty(sku)}")
            elif choice == "2":
                sku, qty = parse(input("Hàng nhập: "))
                remaining = store.stock.add(sku, qty)
                print(f"Đã nhập {qty} {sku}. Tồn: {remaining}")
            elif choice == "3":
                sku, qty = parse(input("Hàng xuất: "))
                remaining = store.stock.take(sku, qty)
                print(f"Đã xuất {qty} {sku}. Tồn: {remaining}")
            elif choice == "4":
                print("1. Danh sách các cặp")
                print("2. Bảng băm")
                solution = input("Chọn giải pháp (1-2): ").strip()
                if solution in ("1", "2"):
                    cls = StockV1 if solution == "1" else StockV2
                    switch(store, cls)
                    print(f"Đang dùng giải pháp {solution}, giữ {store.stock.size()} mã.")
                else:
                    print("Lựa chọn không hợp lệ.")
            elif choice == "5":
                print("n | giải pháp 1 (ms) | giải pháp 2 (ms)")
                for n, list_ms, table_ms in benchmark(SIZES):
                    print(f"{n} | {list_ms:.1f} | {table_ms:.1f}")
            elif choice == "6":
                print(f"Sổ tồn có {store.stock.size()} mã. Tạm biệt!")
                return
            else:
                print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 6.")
        except ValueError as error:
            print(f"Lỗi: {error}")
        except EOFError:
            return


if __name__ == "__main__":
    main()

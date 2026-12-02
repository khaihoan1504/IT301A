"""Chương trình menu dòng lệnh bảng xếp hạng Liên Quân. Chạy: python main.py"""
from xep_hang import make_players, top_fast, rank_fast, find_player, apply_match, benchmark

SIZES = (500, 1000, 2000)


def show_menu():
    """Có sẵn. In menu chính."""
    print()
    print("===== GARENA LIÊN QUÂN - BẢNG XẾP HẠNG MÙA 30 =====")
    print("1. Xem top k")
    print("2. Cập nhật điểm sau trận")
    print("3. Tra cứu hạng")
    print("4. Đo so sánh bản cũ và bản mới")
    print("5. Thoát")


def top_menu(players):
    """Chức năng 1: hỏi k (số nguyên dương), in top k "<hạng>. <tên> - <điểm> điểm"."""
    try:
        k = int(input("Số người: ").strip())
        if k <= 0:
            raise ValueError
    except ValueError:
        print("Lỗi: Số người phải là số nguyên dương")
        return
    for rank, (name, score) in enumerate(top_fast(players, k), 1):
        print(f"{rank}. {name} - {score} điểm")


def match_menu(players):
    """Chức năng 2: hỏi tên và điểm trận; in điểm mới và hạng mới, hoặc "Lỗi: <thông báo>"."""
    name = input("Tên người chơi: ")
    delta = input("Điểm trận (+/-): ")
    try:
        player = apply_match(players, name, delta)
    except ValueError as error:
        print(f"Lỗi: {error}")
    else:
        rank = rank_fast(players, player[0])
        print(f"{player[0]} có {player[1]} điểm, hạng {rank}/{len(players)}.")


def benchmark_menu():
    """Chức năng 4: in bảng thời gian tra hạng của bản cũ và bản mới với n = 500, 1.000, 2.000."""
    print("n | bản cũ (ms) | bản mới (ms)")
    previous = None
    for n, ms_slow, ms_fast in benchmark(SIZES):
        ratio_slow = f" (x{ms_slow / previous[0]:.1f})" if previous else ""
        ratio_fast = f" (x{ms_fast / previous[1]:.1f})" if previous else ""
        print(f"{n} | {ms_slow:.3f}{ratio_slow} | {ms_fast:.3f}{ratio_fast}")
        previous = ms_slow, ms_fast


def main():
    """Vòng lặp menu: đọc lựa chọn 1-5; lựa chọn sai in thông báo và hỏi lại."""
    players = make_players()
    while True:
        show_menu()
        try:
            choice = input("Chọn chức năng (1-5): ").strip()
            if choice == "1":
                top_menu(players)
            elif choice == "2":
                match_menu(players)
            elif choice == "3":
                name = input("Tên người chơi: ")
                player = find_player(players, name)
                if player is None:
                    print(f"Không có người chơi {name.strip()}")
                else:
                    rank = rank_fast(players, player[0])
                    print(f"Hạng của {player[0]}: {rank}/{len(players)} ({player[1]} điểm).")
            elif choice == "4":
                benchmark_menu()
            elif choice == "5":
                print("Đã khóa bảng xếp hạng. GG!")
                break
            else:
                print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.")
        except (EOFError, KeyboardInterrupt):
            print()
            break


if __name__ == "__main__":
    main()

"""Thử tính ổn định và thời gian sorted trên bốn kiểu dữ liệu.

Nguồn: https://docs.python.org/3.12/howto/sorting.html
https://github.com/python/cpython/blob/3.12/Objects/listsort.txt
"""
import random
import timeit


def main():
    rng = random.Random(10)
    n = 200000
    random_numbers = list(range(n))
    rng.shuffle(random_numbers)
    ascending = list(range(n))
    descending = ascending[::-1]
    nearly_sorted = ascending[:]
    # Chọn đúng 1% chỉ số khác nhau, đổi chỗ theo từng cặp.
    positions = rng.sample(range(n), n // 100)
    for i in range(0, len(positions), 2):
        left, right = positions[i], positions[i + 1]
        nearly_sorted[left], nearly_sorted[right] = nearly_sorted[right], nearly_sorted[left]

    print("Dữ liệu 200.000 số | Thời gian sorted (ms/lần, nhỏ nhất 5 nhóm x 3 lần)")
    for name, numbers in (("Ngẫu nhiên", random_numbers), ("Đã xếp", ascending),
                          ("Xếp ngược", descending), ("Đã xếp, đảo 1%", nearly_sorted)):
        samples = timeit.repeat(lambda: sorted(numbers), repeat=5, number=3)
        print(f"{name} | {min(samples) * 1000 / 3:.3f}")

    players = [["ShadowFox", 2350], ["Bông", 1980], ["KiraVN", 2350], ["Zed99", 1980]]
    ranked = sorted(players, key=lambda player: player[1], reverse=True)
    assert [player[0] for player in ranked] == ["ShadowFox", "KiraVN", "Bông", "Zed99"]
    print("Minh họa ổn định:", ranked)
    print("ShadowFox trước KiraVN; Bông trước Zed99 dù cùng điểm trong mỗi cặp.")
    print("Các đoạn đã có thứ tự giúp thuật toán giảm công việc sắp xếp.")


if __name__ == "__main__":
    main()

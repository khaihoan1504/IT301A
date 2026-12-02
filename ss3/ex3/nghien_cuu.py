"""Đo report_fast; chạy python nghien_cuu.py trong thư mục ex3.

Nguồn: https://docs.python.org/3.12/library/time.html#time.perf_counter
https://docs.python.org/3.12/library/timeit.html#timeit.Timer.repeat
"""
import statistics
import time
import timeit

from bao_cao_ca import make_big_orders, report_fast


def main():
    # Tạo dữ liệu trước khi bấm giờ, không tính thời gian in kết quả.
    orders = make_big_orders(50000)
    single_times = []
    for _ in range(20):
        start = time.perf_counter()
        report_fast(orders, 3)
        single_times.append((time.perf_counter() - start) * 1000)

    batch_times = timeit.repeat(lambda: report_fast(orders, 3), repeat=5, number=10)
    repeat_times = [elapsed * 1000 / 10 for elapsed in batch_times]
    print("Cách đo | Nhỏ nhất (ms/lần) | Lớn nhất | Trung vị")
    for name, samples in (("20 lần perf_counter", single_times),
                          ("timeit.repeat (5 nhóm, 10 lần/nhóm)", repeat_times)):
        print(f"{name} | {min(samples):.3f} | {max(samples):.3f} | {statistics.median(samples):.3f}")
    print("Chênh lệch do lịch CPU, tiến trình nền, cache và tần số CPU.")
    print("Min mô tả lần ít nhiễu nhất; trung vị giảm ảnh hưởng của lần chậm bất thường.")
    print("timeit mặc định tạm tắt garbage collector; mỗi giá trị trên là thời gian trung bình một lần trong nhóm.")


if __name__ == "__main__":
    main()

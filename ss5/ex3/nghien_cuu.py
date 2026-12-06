"""Thử list/tuple và so sánh kích thước lru_cache khi tách chuỗi.

Nguồn: https://docs.python.org/3.12/library/functools.html#functools.lru_cache
https://docs.python.org/3.12/glossary.html#term-hashable
Chạy: python nghien_cuu.py
"""
from functools import lru_cache
import platform
import timeit

from tach_tu_khoa import make_keywords


def make_counter(maxsize):
    """Mỗi cấu hình có cache riêng; tuple từ khóa là một phần của khóa cache."""
    @lru_cache(maxsize=maxsize)
    def count(text, keywords):
        if text == "":
            return 1
        total = 0
        for word in keywords:
            if text.startswith(word):
                total += count(text[len(word):], keywords)
        return total
    return count


def measure(counter, text, keywords):
    """Lấy lần nhanh nhất trong 3 lượt, mỗi lượt bắt đầu với cache rỗng."""
    def cold_call():
        counter.cache_clear()
        return counter(text, keywords)

    samples = timeit.repeat(cold_call, repeat=3, number=1)
    counter.cache_clear()
    answer = counter(text, keywords)
    return answer, counter.cache_info(), min(samples) * 1000


def main():
    print("Python", platform.python_version(), "|", platform.platform())
    text = "sacduphong" * 10
    words_list = make_keywords()
    unlimited = make_counter(None)
    try:
        unlimited(text, words_list)
    except TypeError as error:
        print("Truyền list:", type(error).__name__, "-", error)

    words_tuple = tuple(words_list)
    print("Sửa bằng tuple:", unlimited(text, words_tuple))
    print("maxsize | số cách | cache_info sau một lần gọi với cache rỗng | ms")
    for maxsize, counter in ((None, unlimited), (2, make_counter(2))):
        answer, info, milliseconds = measure(counter, text, words_tuple)
        assert answer == 59049
        print(f"{maxsize} | {answer} | {info} | {milliseconds:.3f}")
    print("maxsize nhỏ có thể loại kết quả còn cần dùng, làm tăng số cache misses.")
    print("Cache giữ tham số và kết quả cho tới khi bị loại hoặc cache_clear được gọi.")


if __name__ == "__main__":
    main()

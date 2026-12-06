"""Nghiệp vụ tách chuỗi tìm kiếm viết liền không dấu thành từ khóa, cho ô tìm kiếm của Điện Máy Xanh.

Khách hay gõ liền không dấu, ví dụ "tainghebluetooth". Hệ thống tách chuỗi thành dãy từ khóa có trong từ điển
(từ khóa là chuỗi chữ cái thường a-z). Một "cách tách" là một dãy từ khóa ghép lại đúng bằng chuỗi.
"""
import timeit
from functools import lru_cache

SAMPLE_KEYWORDS = ["tai", "nghe", "tainghe", "blue", "tooth", "bluetooth", "sac", "du", "phong", "duphong",
                   "sacduphong", "khong", "day", "khongday", "loa", "may", "tinh", "maytinh"]


def make_keywords():
    """Có sẵn. Trả về bản sao từ điển mẫu."""
    return SAMPLE_KEYWORDS[:]


def normalize(text):
    """Có sẵn. Bỏ khoảng trắng, đổi chữ thường; chuỗi rỗng hoặc có ký tự ngoài a-z báo ValueError."""
    text = "".join(text.split()).lower()
    if not text or not all("a" <= ch <= "z" for ch in text):
        raise ValueError("Chuỗi chỉ được gồm chữ cái a-z không dấu")
    return text


def count_slow(text, keywords):
    """Có sẵn. Bản cũ đang chạy, KHÔNG sửa. Số cách tách text thành dãy từ khóa trong keywords."""
    if text == "":
        return 1
    total = 0
    for word in keywords:
        if text.startswith(word):
            total += count_slow(text[len(word):], keywords)
    return total


def count_fast(text, keywords):
    """Cùng kết quả với count_slow; chuỗi 300 ký tự trong 1 giây. Không gọi count_slow, không làm đổi keywords."""
    n = len(text)
    counts = [0] * (n + 1)
    counts[n] = 1
    # Tính mỗi vị trí một lần từ phải sang trái, không tạo chuỗi hậu tố.
    for index in range(n - 1, -1, -1):
        for word in keywords:
            if text.startswith(word, index):
                counts[index] += counts[index + len(word)]
    return counts[0]


def best_split(text, keywords):
    """Cách tách ít từ khóa nhất (list từ khóa); nhiều cách cùng số từ thì lấy cách nhỏ nhất khi so sánh hai list
    (so từng từ theo thứ tự chữ cái); không tách được trả None. Chuỗi 300 ký tự trong 1 giây."""
    n = len(text)
    lengths = [None] * (n + 1)
    first_words = [None] * (n + 1)
    lengths[n] = 0
    for index in range(n - 1, -1, -1):
        for word in keywords:
            next_index = index + len(word)
            if not text.startswith(word, index) or lengths[next_index] is None:
                continue
            candidate_length = 1 + lengths[next_index]
            # Cùng số từ: từ đầu khác nhau quyết định thứ tự hai list.
            if (lengths[index] is None or candidate_length < lengths[index]
                    or (candidate_length == lengths[index] and word < first_words[index])):
                lengths[index] = candidate_length
                first_words[index] = word
    if lengths[0] is None:
        return None
    result = []
    index = 0
    while index < n:
        word = first_words[index]
        result.append(word)
        index += len(word)
    return result


def add_keyword(keywords, text):
    """Thêm từ khóa (chữ thường a-z, 2 đến 20 ký tự, chưa có) vào cuối từ điển, trả về từ khóa. Lỗi (từ điển giữ nguyên):
    "Từ khóa phải gồm 2 đến 20 chữ cái a-z", "Từ khóa <từ> đã có"."""
    word = text.strip().lower()
    if not 2 <= len(word) <= 20 or not all("a" <= ch <= "z" for ch in word):
        raise ValueError("Từ khóa phải gồm 2 đến 20 chữ cái a-z")
    if word in keywords:
        raise ValueError(f"Từ khóa {word} đã có")
    keywords.append(word)
    return word


def benchmark(repeats, number=1):
    """Với từng k trong repeats, chuỗi là "sacduphong" lặp k lần, từ điển mẫu: đo bằng timeit một lần count_slow và count_fast (ms).
    Trả về list bộ (k, ms bản cũ, ms bản mới)."""
    keywords = make_keywords()
    rows = []
    for k in repeats:
        text = "sacduphong" * k
        ms_slow = timeit.timeit(lambda: count_slow(text, keywords), number=number) * 1000 / number
        ms_fast = timeit.timeit(lambda: count_fast(text, keywords), number=number) * 1000 / number
        rows.append((k, ms_slow, ms_fast))
    return rows

"""Kiểm tra nối lại head/tail và thêm lại mã đã phát hoặc đã bỏ."""
import pytest

from hang_cho import PlayQueue


def make_queue():
    queue = PlayQueue()
    for code in ("ZM001", "ZM002", "ZM003"):
        queue.add_song(code, code)
    return queue


@pytest.mark.parametrize("code, expected", [
    ("ZM001", ["ZM002", "ZM003"]),
    ("ZM002", ["ZM001", "ZM003"]),
    ("ZM003", ["ZM001", "ZM002"]),
])
def test_bo_dau_giua_cuoi_va_cho_them_lai_ma(code, expected):
    queue = make_queue()
    assert queue.remove_song(code) == f"Đã bỏ: {code} - {code}"
    assert queue.to_lines() == [f"{i}. {value} - {value}" for i, value in enumerate(expected, 1)]
    assert queue.size == 2 and queue.tail.next is None
    assert queue.add_song(code, "Mới") == f"Đã thêm: {code} - Mới"
    assert queue.size == 3 and queue.tail.value == f"{code} - Mới"


def test_bo_node_duy_nhat_roi_them_tiep():
    queue = PlayQueue()
    queue.add_song("ZM001", "A")
    assert queue.remove_song(" zm001 ") == "Đã bỏ: ZM001 - A"
    assert queue.head is None and queue.tail is None and queue.size == 0
    queue.add_song("ZM001", "B")
    assert queue.head is queue.tail and queue.tail.next is None
    assert queue.to_lines() == ["1. ZM001 - B"]


def test_ma_da_phat_duoc_them_lai():
    queue = make_queue()
    queue.play_next()
    assert queue.add_song("zm001", "Phát lại") == "Đã thêm: ZM001 - Phát lại"
    assert queue.size == 3 and queue.tail.value == "ZM001 - Phát lại"


def test_cung_ma_khac_ten_van_la_trung():
    queue = PlayQueue()
    queue.add_song("ZM001", "A")
    node = queue.head
    assert queue.add_song(" zm001 ", "B") == "Bài ZM001 đã có trong hàng chờ."
    assert queue.head is node and queue.tail is node and queue.size == 1


def test_bo_ma_khong_co_khong_doi_lien_ket():
    queue = make_queue()
    head, middle, tail = queue.head, queue.head.next, queue.tail
    assert queue.remove_song(" zm999 ") == "Không tìm thấy bài ZM999 trong hàng chờ."
    assert queue.head is head and head.next is middle and middle.next is tail
    assert queue.tail is tail and tail.next is None and queue.size == 3

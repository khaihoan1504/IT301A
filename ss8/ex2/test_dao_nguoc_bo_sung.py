"""Kiểm tra 10.000 bài và số node thực sự cấp phát của hai cách đảo."""
import dao_nguoc


def make_large():
    playlist = dao_nguoc.Playlist()
    for i in range(10000):
        playlist.add_last(f"ZM{i:05d}")
    return playlist


def test_ban_sao_tao_dung_10000_node(monkeypatch):
    playlist = make_large()
    original_node = dao_nguoc.Node
    allocations = 0

    def counted_node(value, next=None):
        nonlocal allocations
        allocations += 1
        return original_node(value, next)

    monkeypatch.setattr(dao_nguoc, "Node", counted_node)
    result = dao_nguoc.reversed_copy(playlist)
    assert allocations == 10000 and result.size == 10000
    assert result.head.value == "ZM09999" and result.tail.value == "ZM00000"
    assert playlist.head.value == "ZM00000" and playlist.tail.value == "ZM09999"


def test_dao_tai_cho_10000_bai_khong_cap_phat_node(monkeypatch):
    playlist = make_large()
    old_head, old_tail = playlist.head, playlist.tail

    def forbidden_node(*args, **kwargs):
        raise AssertionError("Đảo tại chỗ không được tạo node")

    monkeypatch.setattr(dao_nguoc, "Node", forbidden_node)
    assert dao_nguoc.reverse_in_place(playlist) is None
    assert playlist.head is old_tail and playlist.tail is old_head
    assert playlist.tail.next is None and playlist.size == 10000
    current = playlist.head
    for i in range(9999, -1, -1):
        assert current.value == f"ZM{i:05d}"
        current = current.next
    assert current is None

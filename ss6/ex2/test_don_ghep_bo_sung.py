"""Các bộ dữ liệu phản biện bổ sung, giữ nguyên ba test AI trong tệp gốc."""
import pytest

from don_ghep import OrderArray


def make_array(values):
    array = OrderArray()
    for value in values:
        array.append(value)
    return array


def test_extend_lo_lon_hon_gap_doi_dung_luong():
    array = make_array(["GF00"])
    batch = [f"GF{k:02d}" for k in range(1, 11)]
    array.extend(batch)
    assert array.items() == ["GF00"] + batch
    assert len(array) == 11 and array._capacity >= 11
    assert array._data[len(array):] == [None] * (array._capacity - len(array))


def test_extend_rong_khong_thay_doi_mang():
    array = make_array(["A"])
    backing = array._data
    array.extend([])
    assert array.items() == ["A"] and array._data is backing


@pytest.mark.parametrize("values", [[], ["A", "B"]])
def test_index_of_khong_co_bao_value_error(values):
    array = make_array(values)
    with pytest.raises(ValueError):
        array.index_of("X")
    assert array.items() == values


def test_index_of_lay_lan_dau():
    array = make_array(["X", "A", "X"])
    assert array.index_of("X") == 0


@pytest.mark.parametrize("method", ["remove_all", "remove_all_fast"])
@pytest.mark.parametrize("values, expected, removed", [
    ([], [], 0),
    (["A", "B"], ["A", "B"], 0),
    (["X"], [], 1),
    (["X", "X"], [], 2),
    (["A", "X", "X"], ["A"], 2),
    (["X", "A", "X"], ["A"], 2),
    (["X"] * 4, [], 4),
])
def test_xoa_du_so_luong_giu_thu_tu_va_xoa_tham_chieu_du(method, values, expected, removed):
    array = make_array(values)
    backing = array._data
    capacity = array._capacity
    assert getattr(array, method)("X") == removed
    assert array.items() == expected and len(array) == len(expected)
    assert array._capacity == capacity and array._data is backing
    assert array._data[len(array):] == [None] * (capacity - len(array))


def test_remove_all_fast_khong_goi_pop():
    array = make_array(["X", "A", "X"])

    def forbidden_pop(index):
        raise AssertionError("remove_all_fast không được gọi pop")

    array.pop = forbidden_pop
    assert array.remove_all_fast("X") == 2
    assert array.items() == ["A"]


def test_remove_all_fast_200000_don():
    array = make_array(["X", "Y"] * 100000)
    assert array.remove_all_fast("X") == 100000
    assert array.items() == ["Y"] * 100000
    assert array.moves == 0

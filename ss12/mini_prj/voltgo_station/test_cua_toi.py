"""Test biên cho FR-01–FR-11; chỉ assert và try/except theo C-06."""
import os
from pathlib import Path
import subprocess
import sys

from ctdl import LinkedQueue, LinkedStack
from lich_sac import LichSac
from tram_sac import TramSac
from tien_sac import tien_sac
from ai_thong_ke import bo_phien_xong
from do_hieu_nang import do_goi_het


def assert_error(kind, message, task):
    try:
        task()
    except kind as error:
        assert str(error) == message
    else:
        assert False, f"Thiếu lỗi {kind.__name__}: {message}"


def check_queue(queue, expected):
    assert queue.size() == len(expected)
    assert queue.is_empty() == (len(expected) == 0)
    current = queue.head
    last = None
    for value in expected:
        assert current is not None and current.value == value
        last = current
        current = current.next
    # Kiểm tra trước to_list để phát hiện chu trình mà không treo test.
    assert current is None
    if expected:
        assert queue.tail is last and queue.tail.next is None
        assert queue.peek() == expected[0]
    else:
        assert queue.head is None and queue.tail is None
    assert queue.to_list() == expected


def make_queue(values):
    queue = LinkedQueue()
    for value in values:
        queue.enqueue(value)
    return queue


# ---------- Phần 1: hàng đợi ----------
def test_queue_rong_va_ngoai_le_khong_doi_trang_thai():
    queue = LinkedQueue()
    check_queue(queue, [])
    assert_error(IndexError, "hàng đợi rỗng", queue.dequeue)
    assert_error(IndexError, "hàng đợi rỗng", queue.peek)
    assert queue.roi_hang("A") is False
    check_queue(queue, [])


def test_queue_fifo_lay_het_roi_them_lai():
    queue = make_queue(["A", "B", "C"])
    check_queue(queue, ["A", "B", "C"])
    assert queue.dequeue() == "A"
    check_queue(queue, ["B", "C"])
    assert queue.dequeue() == "B"
    check_queue(queue, ["C"])
    assert queue.head is queue.tail
    assert queue.dequeue() == "C"
    check_queue(queue, [])
    queue.enqueue("D")
    check_queue(queue, ["D"])
    assert queue.head is queue.tail


def test_queue_roi_hang_dau():
    queue = make_queue(["A", "B", "C"])
    assert queue.roi_hang("A") is True
    check_queue(queue, ["B", "C"])


def test_queue_roi_hang_giua():
    queue = make_queue(["A", "B", "C"])
    assert queue.roi_hang("B") is True
    check_queue(queue, ["A", "C"])


def test_queue_roi_hang_cuoi_roi_noi_tiep():
    queue = make_queue(["A", "B", "C"])
    assert queue.roi_hang("C") is True
    check_queue(queue, ["A", "B"])
    queue.enqueue("D")
    check_queue(queue, ["A", "B", "D"])


def test_queue_roi_hang_node_duy_nhat_roi_them():
    queue = make_queue(["A"])
    assert queue.roi_hang("A") is True
    check_queue(queue, [])
    queue.enqueue(None)
    check_queue(queue, [None])
    assert queue.dequeue() is None
    check_queue(queue, [])


def test_queue_roi_hang_khong_co_giu_dung_node():
    queue = make_queue(["A", "B"])
    head, tail = queue.head, queue.tail
    assert queue.roi_hang("X") is False
    assert queue.head is head and queue.tail is tail and head.next is tail
    check_queue(queue, ["A", "B"])


def test_queue_roi_hang_chi_bo_lan_dau_gia_tri_trung():
    queue = make_queue(["A", "B", "A"])
    old_tail = queue.tail
    assert queue.roi_hang("A") is True
    check_queue(queue, ["B", "A"])
    assert queue.tail is old_tail


# ---------- Phần 1: ngăn xếp ----------
def test_stack_rong_pop_peek_clear():
    stack = LinkedStack()
    assert stack.is_empty() and stack.size() == 0
    assert_error(IndexError, "ngăn xếp rỗng", stack.pop)
    assert_error(IndexError, "ngăn xếp rỗng", stack.peek)
    stack.clear()
    assert stack.head is None and stack.size() == 0


def test_stack_lifo_peek_khong_lay_ra_va_them_lai():
    stack = LinkedStack()
    for value in [1, 2, 3]:
        stack.push(value)
    assert stack.size() == 3 and not stack.is_empty()
    assert stack.peek() == stack.peek() == 3 and stack.size() == 3
    assert stack.pop() == 3 and stack.size() == 2
    assert stack.pop() == 2 and stack.size() == 1
    assert stack.pop() == 1 and stack.size() == 0 and stack.is_empty()
    stack.push(None)
    assert stack.peek() is None and stack.size() == 1
    assert stack.pop() is None and stack.is_empty()


def test_stack_clear_khong_con_du_lieu_cu():
    stack = LinkedStack()
    for value in [1, 2, 3]:
        stack.push(value)
    stack.clear()
    assert stack.head is None and stack.size() == 0 and stack.is_empty()
    assert_error(IndexError, "ngăn xếp rỗng", stack.peek)
    stack.push(4)
    assert stack.size() == 1 and stack.pop() == 4 and stack.size() == 0


# ---------- Phần 1: lịch sạc và hai lịch sử ----------
def test_lich_rong_va_mot_lich_hoan_tac_lam_lai():
    lich = LichSac()
    assert lich.hoan_tac() is None and lich.lam_lai() is None
    assert lich.huy_lich("A") is False
    assert lich.ds_lich == [] and lich._lich_su.size() == 0
    lich.dat_lich("A")
    assert lich.hoan_tac() == "A" and lich.ds_lich == []
    assert lich.lam_lai() == "A" and lich.ds_lich == ["A"]
    assert lich.lam_lai() is None


def test_lich_huy_giua_hoan_tac_ve_dung_vi_tri():
    lich = LichSac()
    for value in ["A", "B", "C", "D"]:
        lich.dat_lich(value)
    assert lich.huy_lich("B") is True and lich.ds_lich == ["A", "C", "D"]
    assert lich.hoan_tac() == "B" and lich.ds_lich == ["A", "B", "C", "D"]
    assert lich.lam_lai() == "B" and lich.ds_lich == ["A", "C", "D"]


def test_lich_huy_dau_cuoi_duy_nhat_va_hoan_tac():
    for initial, target in [(["A", "B", "C"], "A"), (["A", "B", "C"], "C"), (["A"], "A")]:
        lich = LichSac()
        for value in initial:
            lich.dat_lich(value)
        assert lich.huy_lich(target) is True
        assert lich.ds_lich == [value for value in initial if value != target]
        assert lich.hoan_tac() == target and lich.ds_lich == initial


def test_lich_dat_trung_khong_mat_redo():
    lich = LichSac()
    lich.dat_lich("A")
    lich.dat_lich("B")
    lich.hoan_tac()
    assert_error(ValueError, "Xe đã có lịch sạc", lambda: lich.dat_lich("A"))
    assert lich.ds_lich == ["A"] and lich._lich_su.size() == 1 and lich._lam_lai.size() == 1
    assert lich.lam_lai() == "B" and lich.ds_lich == ["A", "B"]


def test_lich_huy_khong_co_khong_ghi_lich_su_hay_mat_redo():
    lich = LichSac()
    lich.dat_lich("A")
    lich.dat_lich("B")
    lich.hoan_tac()
    assert lich.huy_lich("X") is False
    assert lich.ds_lich == ["A"] and lich._lich_su.size() == 1 and lich._lam_lai.size() == 1
    assert lich.lam_lai() == "B" and lich.ds_lich == ["A", "B"]


def test_lich_nhieu_lan_undo_redo_khong_mat_nhanh_con_lai():
    lich = LichSac()
    for value in ["A", "B", "C"]:
        lich.dat_lich(value)
    lich.huy_lich("B")
    assert lich.hoan_tac() == "B" and lich.ds_lich == ["A", "B", "C"]
    assert lich.hoan_tac() == "C" and lich.ds_lich == ["A", "B"]
    assert lich.hoan_tac() == "B" and lich.ds_lich == ["A"]
    assert lich.lam_lai() == "B" and lich.ds_lich == ["A", "B"]
    assert lich.lam_lai() == "C" and lich.ds_lich == ["A", "B", "C"]
    assert lich.lam_lai() == "B" and lich.ds_lich == ["A", "C"]
    assert lich.lam_lai() is None


def test_lich_dat_moi_thanh_cong_xoa_redo():
    lich = LichSac()
    lich.dat_lich("A")
    lich.dat_lich("B")
    lich.hoan_tac()
    lich.dat_lich("C")
    assert lich.ds_lich == ["A", "C"] and lich.lam_lai() is None
    assert lich.hoan_tac() == "C" and lich.ds_lich == ["A"]


def test_lich_huy_moi_thanh_cong_xoa_redo():
    lich = LichSac()
    for value in ["A", "B", "C"]:
        lich.dat_lich(value)
    lich.hoan_tac()
    assert lich.huy_lich("A") is True and lich.ds_lich == ["B"]
    assert lich.lam_lai() is None
    assert lich.hoan_tac() == "A" and lich.ds_lich == ["A", "B"]


# ---------- Phần 2: điều phối, tính tiền và báo cáo ----------
def test_tram_pin_bien_va_loi_khong_thay_hang():
    tram = TramSac()
    assert tram.xe_den(" 51k-001.00 ", "0") == ("uu_tien", "51K-001.00")
    assert tram.xe_den("51K-002.00", "19")[0] == "uu_tien"
    assert tram.xe_den("30A-001.00", "20")[0] == "thuong"
    assert tram.xe_den("30A-002.00", "100")[0] == "thuong"
    for bad in ["", "x", "-1", "101", "1.5"]:
        assert_error(ValueError, "Pin phải là số nguyên từ 0 đến 100", lambda: tram.xe_den("51K-003.00", bad))
    assert_error(ValueError, "Biển số không hợp lệ", lambda: tram.xe_den("khong-dung", "50"))
    assert tram.so_xe_cho() == (2, 2)


def test_tram_trung_ma_o_ca_hai_hang_va_co_the_vao_lai():
    tram = TramSac()
    tram.xe_den("51K-001.00", "10")
    tram.xe_den("30A-001.00", "80")
    assert_error(ValueError, "Xe đã có trong hàng chờ", lambda: tram.xe_den(" 51k-001.00 ", "80"))
    assert_error(ValueError, "Xe đã có trong hàng chờ", lambda: tram.xe_den("30a-001.00", "10"))
    assert tram.so_xe_cho() == (1, 1)
    assert tram.goi_xe() == "51K-001.00"
    assert tram.xe_den("51K-001.00", "80")[0] == "thuong"
    assert tram.so_xe_cho() == (0, 2)


def test_tram_uu_tien_ba_xe_roi_den_xe_thuong():
    tram = TramSac()
    uu_tien = [f"51K-{i:03d}.00" for i in range(1, 6)]
    thuong = [f"30A-{i:03d}.00" for i in range(1, 3)]
    for bien_so in uu_tien:
        tram.xe_den(bien_so, "10")
    for bien_so in thuong:
        tram.xe_den(bien_so, "80")
    expected = uu_tien[:3] + thuong[:1] + uu_tien[3:] + thuong[1:]
    assert [tram.goi_xe() for _ in range(7)] == expected
    assert tram.so_xe_cho() == (0, 0) and tram.goi_xe() is None
    assert list(tram.gan_day) == expected[-5:] and tram.gan_day.maxlen == 5


def test_tram_chi_co_uu_tien_van_goi_tiep_nhung_thuong_den_phai_duoc_phuc_vu():
    tram = TramSac()
    for i in range(1, 5):
        tram.xe_den(f"51K-{i:03d}.00", "10")
    assert [tram.goi_xe() for _ in range(4)] == [f"51K-{i:03d}.00" for i in range(1, 5)]
    tram.xe_den("51K-005.00", "10")
    tram.xe_den("30A-001.00", "80")
    assert tram.goi_xe() == "30A-001.00"
    assert tram.goi_xe() == "51K-005.00"


def test_tram_roi_hang_uu_tien_va_thuong_roi_them_lai():
    tram = TramSac()
    for i in range(1, 4):
        tram.xe_den(f"51K-{i:03d}.00", "10")
    tram.xe_den("30A-001.00", "80")
    assert tram.roi_hang(" 51k-002.00 ") is True
    assert tram.roi_hang("30A-001.00") is True
    assert tram.roi_hang("30A-999.00") is False
    assert tram.so_xe_cho() == (2, 0)
    assert tram.hang_uu_tien.to_list() == ["51K-001.00", "51K-003.00"]
    tram.xe_den("51K-002.00", "90")
    assert tram.so_xe_cho() == (2, 1)
    assert_error(ValueError, "Biển số không hợp lệ", lambda: tram.roi_hang("?"))


def test_tien_sac_cac_moc_va_bang_gia_khac():
    for kwh, expected in [(0, 0), (1, 3500), (10, 35000), (11, 39000),
                          (30, 115000), (31, 119500), (35, 137500), (200, 880000)]:
        assert tien_sac(kwh) == expected
    bang = [(2, 100), (3, 250), (None, 400)]
    for kwh, expected in [(0, 0), (2, 200), (3, 450), (5, 950), (6, 1350), (10, 2950)]:
        assert tien_sac(kwh, bang) == expected
    assert tien_sac(12, [(None, 7)]) == 84
    assert bang == [(2, 100), (3, 250), (None, 400)]


def test_bo_phien_xong_lien_nhau_khong_sua_dau_vao():
    ds = [{"bien_so": "A", "kwh": 10, "trang_thai": "xong"},
          {"bien_so": "B", "kwh": 20, "trang_thai": "xong"},
          {"bien_so": "C", "kwh": 5, "trang_thai": "dang_sac"}]
    before = [phien.copy() for phien in ds]
    result = bo_phien_xong(ds)
    assert result == [ds[2]] and result is not ds and ds == before
    assert bo_phien_xong([]) == []
    assert bo_phien_xong(ds[:2]) == []


def test_do_hieu_nang_dinh_dang_va_lam_tron():
    rows = do_goi_het((5, 10))
    assert [row[0] for row in rows] == [5, 10]
    for row in rows:
        assert len(row) == 4
        for value in row[1:]:
            assert value >= 0 and round(value, 1) == value


# ---------- Kiểm thử menu theo mục 3.2 SRS ----------
def run_menu(keys):
    return subprocess.run(
        [sys.executable, "main.py"], input="\n".join(keys) + "\n",
        capture_output=True, text=True, encoding="utf-8", timeout=20,
        cwd=Path(__file__).resolve().parent,
        env=dict(os.environ, PYTHONIOENCODING="utf-8"),
    )


def test_menu_loi_nhap_va_cac_dong_lich_sac():
    result = run_menu([
        "7", "8", "6", "51K-111.11", "5", "sai", "5", "51k-111.11",
        "5", "51K-111.11", "7", "8", "6", "51K-111.11", "7", "8",
        "9", "0", "9", "201", "9", "abc", "9", "35", "", "11", "0",
    ])
    assert result.returncode == 0 and "Traceback" not in result.stderr
    out = result.stdout
    assert out.count("===== VOLTGO - QUẢN LÝ TRẠM SẠC =====") == 1
    assert "Không có thao tác để hoàn tác.\nLịch sạc: trống" in out
    assert "Không có thao tác để làm lại.\nLịch sạc: trống" in out
    assert "Lỗi: Không có lịch của xe này\nLịch sạc: trống" in out
    assert "Lỗi: Biển số không hợp lệ\n\n" in out
    assert "Lỗi: Biển số không hợp lệ\nLịch sạc:" not in out
    assert "Lỗi: Xe đã có lịch sạc\nLịch sạc:" not in out
    assert "Đã huỷ lịch của 51K-111.11." in out
    assert out.count("Lỗi: Số kWh phải là số nguyên từ 1 đến 200") == 3
    assert "Tiền sạc 35 kWh: 137.500đ" in out
    assert out.count("Lựa chọn không hợp lệ, vui lòng nhập số từ 0 đến 10.") == 2
    assert out.rstrip().endswith("Tạm biệt!")


def test_menu_hang_cho_du_lieu_sai_va_roi_hang():
    result = run_menu([
        "1", "sai", "10", "1", "51K-111.11", "abc", "1", "51k-111.11", "19",
        "1", "30A-111.11", "20", "1", "51K-111.11", "90", "3", "51k-111.11",
        "3", "51K-999.99", "2", "2", "4", "0",
    ])
    assert result.returncode == 0 and "Traceback" not in result.stderr
    out = result.stdout
    assert "Lỗi: Biển số không hợp lệ" in out
    assert "Lỗi: Pin phải là số nguyên từ 0 đến 100" in out
    assert "Lỗi: Xe đã có trong hàng chờ" in out
    assert "Xe 51K-111.11 đã rời hàng chờ." in out
    assert "Lỗi: Không tìm thấy xe trong hàng chờ" in out
    assert "Mời xe 30A-111.11 vào trụ sạc." in out
    assert "Không có xe đang chờ." in out
    assert "Ưu tiên (0): trống" in out and "Thường (0): trống" in out
    assert "Vừa gọi: 30A-111.11" in out

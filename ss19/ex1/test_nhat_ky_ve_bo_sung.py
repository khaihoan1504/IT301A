from nhat_ky_ve import merge_logs, valid_tickets


def test_trung_khong_lien_ke_khi_cung_thoi_diem():
    first = ("07:00:00", "G01", "bán", "V01")
    second = ("07:00:00", "G02", "bán", "V02")
    log_a = [first, second]
    log_b = [first]
    merged, dropped = merge_logs(log_a, log_b)
    assert merged == [first, second]
    assert dropped == 1
    assert log_a == [first, second]
    assert log_b == [first]


def test_phan_du_van_phai_bo_trung():
    first = ("07:00:00", "G01", "bán", "V01")
    second = ("07:00:00", "G02", "bán", "V02")
    log = [first, second, first]
    for log_a, log_b in (([], log), (log, [])):
        merged, dropped = merge_logs(log_a, log_b)
        assert merged == [first, second]
        assert dropped == 1
        assert merged is not log


def test_huy_roi_ban_lai_dung_thu_tu_ban_moi():
    log = [
        ("07:00:00", "G01", "bán", "V01"),
        ("07:01:00", "G02", "bán", "V02"),
        ("07:02:00", "G03", "hủy", "V01"),
        ("07:03:00", "G04", "bán", "V01"),
        ("07:04:00", "G05", "bán", "V01"),
    ]
    assert valid_tickets(log) == (
        ["V02", "V01"],
        ["07:04:00 G05: vé V01 đã bán"],
    )


def test_hai_nhat_ky_rong_tra_list_moi():
    log_a = []
    log_b = []
    merged, dropped = merge_logs(log_a, log_b)
    assert merged == []
    assert dropped == 0
    assert merged is not log_a
    assert merged is not log_b

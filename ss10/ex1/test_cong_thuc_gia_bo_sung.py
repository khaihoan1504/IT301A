"""Kiểm tra chia làm tròn xuống, số nguyên lớn và token không phải toán tử đơn."""
import pytest

from cong_thuc_gia import evaluate


@pytest.mark.parametrize("formula, expected", [
    ("-7 3 /", -3),
    ("7 -3 /", -3),
    ("-7 -3 /", 2),
    ("9007199254740993 1 +", 9007199254740994),
    ("120000 15000 - 2 *", 210000),
])
def test_chia_nguyen_va_tinh_chinh_xac(formula, expected):
    assert evaluate(formula) == expected


@pytest.mark.parametrize("token", ["+-", "*/", "--2"])
def test_token_la_phai_bao_dung_ky_hieu(token):
    with pytest.raises(ValueError) as error:
        evaluate(f"10 2 {token}")
    assert str(error.value) == f"Ký hiệu không hợp lệ: {token}"

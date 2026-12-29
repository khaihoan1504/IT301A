import random

import pytest

from dem_don_ai import count_between, count_between_v2, lower, upper


TIMES = ["07:05", "07:30", "08:45", "09:15", "10:40"]
CASES = [
    (["08:00"], "07:00", "09:00", 1),
    (TIMES, "09:00", "11:00", 2),
    (TIMES, "07:00", "11:00", 5),
    (["08:00", "09:00", "10:00"], "08:00", "09:00", 1),
    (["08:00", "09:00", "10:00"], "09:00", "09:00", 0),
    (TIMES, "10:00", "08:00", 0),
    ([], "07:00", "09:00", 0),
    (["08:00", "09:00", "09:00", "10:00"], "08:00", "09:00", 1),
    (TIMES, "11:00", "12:00", 0),
]


@pytest.mark.parametrize("algorithm", (count_between, count_between_v2))
@pytest.mark.parametrize("times, start, end, expected", CASES)
def test_du_lieu_lam_lo_loi(algorithm, times, start, end, expected):
    snapshot = list(times)
    assert algorithm(times, start, end) == expected
    assert times == snapshot


@pytest.mark.parametrize("algorithm", (count_between, count_between_v2))
def test_khung_lien_nhau_khong_dem_trung(algorithm):
    times = ["08:00", "09:00", "09:00", "10:00"]
    first = algorithm(times, "07:00", "09:00")
    second = algorithm(times, "09:00", "11:00")
    assert (first, second) == (1, 3)
    assert first + second == len(times)


@pytest.mark.parametrize("times", ([], ["08:00"], ["08:00", "09:00", "09:00", "10:00"]))
def test_can_tim_kiem_tren_toan_bo_khoang(times):
    for target in ("07:00", "08:00", "09:00", "10:00", "11:00"):
        assert lower(times, target) == sum(value < target for value in times)
        assert upper(times, target) == sum(value <= target for value in times)


def clock(minutes):
    return f"{minutes // 60:02d}:{minutes % 60:02d}"


@pytest.mark.parametrize("algorithm", (count_between, count_between_v2))
def test_mot_nghin_list_ngau_nhien(algorithm):
    rng = random.Random(21)
    for _ in range(1000):
        times = sorted(clock(rng.randint(0, 1439)) for _ in range(rng.randint(0, 30)))
        start = clock(rng.randint(0, 1439))
        end = clock(rng.randint(0, 1439))
        snapshot = list(times)
        expected = sum(start <= value < end for value in times)
        assert algorithm(times, start, end) == expected
        assert times == snapshot

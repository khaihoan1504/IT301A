import random

import pytest

from xep_hang_chuyen import comes_first, rank_trips, rank_trips_v2


CASES = [
    (
        [("FT110", "10:00", 275, 4.6), ("FT108", "06:30", 290, 4.9)],
        ["FT108", "FT110"],
    ),
    (
        [("FT108", "06:30", 290, 4.9), ("FT110", "10:00", 275, 4.6)],
        ["FT108", "FT110"],
    ),
    (
        [("A", "08:00", 300, 4.7), ("B", "09:00", 250, 4.7), ("C", "10:00", 275, 4.7)],
        ["B", "C", "A"],
    ),
    (
        [("A", "08:00", 250, 4.7), ("B", "09:00", 250, 4.7), ("C", "10:00", 250, 4.7)],
        ["A", "B", "C"],
    ),
    (
        [("FT200", "10:00", 250, 4.7), ("FT100", "06:00", 250, 4.7)],
        ["FT200", "FT100"],
    ),
    (
        [("FT110", "10:00", 275, 4.6), ("FT108", "06:30", 290, 4.9), ("FT102", "07:00", 310, 4.8)],
        ["FT108", "FT102", "FT110"],
    ),
]


@pytest.mark.parametrize("algorithm", (rank_trips, rank_trips_v2))
@pytest.mark.parametrize("trips, expected", CASES)
def test_du_lieu_lam_lo_loi(algorithm, trips, expected):
    snapshot = list(trips)
    result = algorithm(trips)
    assert [trip[0] for trip in result] == expected
    assert trips == snapshot
    assert result is not trips


@pytest.mark.parametrize("algorithm", (rank_trips, rank_trips_v2))
@pytest.mark.parametrize("trips", ([], [("FT101", "05:30", 250, 4.8)]))
def test_list_moi_o_nhanh_co_so(algorithm, trips):
    snapshot = list(trips)
    result = algorithm(trips)
    assert result == snapshot
    assert result is not trips
    result.append(("NEW", "12:00", 300, 4.0))
    assert trips == snapshot


def reference_order(trips):
    result = []
    for trip in trips:
        position = len(result)
        key = (-trip[3], trip[2])
        while position > 0 and key < (-result[position - 1][3], result[position - 1][2]):
            position -= 1
        result.insert(position, trip)
    return result


@pytest.mark.parametrize("algorithm", (rank_trips, rank_trips_v2))
def test_mot_nghin_list_ngau_nhien(algorithm):
    rng = random.Random(20)
    for case in range(1000):
        trips = [
            (
                f"FT{case:04d}-{index:02d}",
                "08:00",
                rng.choice((200, 225, 250, 275, 300, 350)),
                rng.choice((4.5, 4.6, 4.7, 4.8, 4.9)),
            )
            for index in range(rng.randint(0, 20))
        ]
        snapshot = list(trips)
        result = algorithm(trips)
        assert result == reference_order(trips)
        assert trips == snapshot
        assert result is not trips


def test_diem_quyet_dinh_truoc_gia():
    high = ("FT108", "06:30", 290, 4.9)
    low = ("FT110", "10:00", 275, 4.6)
    assert comes_first(high, low)
    assert not comes_first(low, high)
    assert not comes_first(high, high)

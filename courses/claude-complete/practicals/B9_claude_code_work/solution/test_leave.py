import pytest
from leave import days_left, carry_over, leave_report


def test_days_left_half_days():
    assert days_left(9.5) == 14.5


def test_days_left_never_negative():
    assert days_left(30) == 0


def test_negative_used_is_an_error():
    with pytest.raises(ValueError):
        days_left(-1)


def test_carry_over_is_capped_at_six():
    assert carry_over(9.5) == 6


def test_carry_over_small_balance():
    assert carry_over(20) == 4


def test_report():
    assert leave_report("Priya", 9.5) == "Priya: 14.5 days left, 6 carry into next year"

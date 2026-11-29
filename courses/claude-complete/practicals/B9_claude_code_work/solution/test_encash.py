# New feature for Practical B9: encashment (policy point 7: up to 10 days can be encashed when you leave).
# These tests fail until encashable() exists in leave.py. Do not change them; fix the code.
import pytest
from leave import encashable


def test_encash_is_capped_at_ten():
    assert encashable(2) == 10          # 22 days left, only 10 can be encashed


def test_encash_small_balance():
    assert encashable(20) == 4


def test_encash_half_days():
    assert encashable(17.5) == 6.5


def test_encash_negative_used_is_an_error():
    with pytest.raises(ValueError):
        encashable(-1)

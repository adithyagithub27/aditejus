# Practical B9 (worked solution): see solution/leave.py
Before (real run on starter/, 2026-10-31): `python -m pytest test_leave.py` -> 2 failed, 4 passed (`test_carry_over_is_capped_at_six`: assert 14.5 == 6, and `test_report`); the full run stops with a collection error because `test_encash.py` cannot import `encashable`. After: 10 passed (real run on solution/).
The correct diff is two small changes:
```python
def carry_over(used, allowance=ALLOWANCE):
    return min(days_left(used, allowance), MAX_CARRY)          # was: return days_left(used, allowance)

MAX_ENCASH = 10
def encashable(used, allowance=ALLOWANCE):
    return min(days_left(used, allowance), MAX_ENCASH)
```
Reject a diff that: edits a test, special-cases test inputs, or copies the cap as a magic number instead of a named constant.
Why reuse days_left(): it already rejects negative days, so encashable(-1) raises ValueError without new code.

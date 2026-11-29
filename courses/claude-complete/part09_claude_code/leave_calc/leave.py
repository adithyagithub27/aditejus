"""Leave calculator for Greenleaf (practice project for the Claude Code lessons).
Policy: 24 days a year, half days count 0.5, at most 6 unused days carry over."""

ALLOWANCE = 24
MAX_CARRY = 6


def days_left(used: float, allowance: float = ALLOWANCE) -> float:
    if used < 0:
        raise ValueError("used days cannot be negative")
    return max(allowance - used, 0)


def carry_over(used: float, allowance: float = ALLOWANCE) -> float:
    """Days that move into next year."""
    return days_left(used, allowance)   # BUG on purpose: the 6-day cap is missing


def leave_report(name: str, used: float) -> str:
    return f"{name}: {days_left(used)} days left, {carry_over(used)} carry into next year"

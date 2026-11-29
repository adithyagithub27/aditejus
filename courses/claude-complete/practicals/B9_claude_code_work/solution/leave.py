"""Leave calculator for Greenleaf (practice project for the Claude Code lessons).
Policy: 24 days a year, half days count 0.5, at most 6 unused days carry over,
at most 10 days can be encashed when you leave the company."""

ALLOWANCE = 24
MAX_CARRY = 6
MAX_ENCASH = 10


def days_left(used: float, allowance: float = ALLOWANCE) -> float:
    if used < 0:
        raise ValueError("used days cannot be negative")
    return max(allowance - used, 0)


def carry_over(used: float, allowance: float = ALLOWANCE) -> float:
    """Days that move into next year."""
    return min(days_left(used, allowance), MAX_CARRY)


def encashable(used: float, allowance: float = ALLOWANCE) -> float:
    """Days that can be paid out when an employee leaves."""
    return min(days_left(used, allowance), MAX_ENCASH)


def leave_report(name: str, used: float) -> str:
    return f"{name}: {days_left(used)} days left, {carry_over(used)} carry into next year"
